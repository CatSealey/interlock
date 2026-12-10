# Adding a Database Provider

How to add a second database provider (Databricks, Postgres, SQL Server) to InterLock.

**Written:** 2026-08-03, after steps 1–9 of the earlier Snowflake-abstraction work.

---

## Read this first

**The mechanical work is small. The design work is not.**

Every seam you need already exists. Implementing the interfaces for a provider whose model resembles Snowflake's is a few days. The expensive part is deciding what InterLock's concepts *mean* on a platform that does not share them — and that is a product decision, not an engineering one.

Do not start this speculatively. Start it when a real customer needs it, so their requirements shape the mapping. The abstraction's value is already banked: provider SQL is isolated, the schema has one source of truth, and adding a provider is additive rather than a rewrite.

---

## The five seams

Everything provider-specific resolves through one function: `resolve_provider()` in [provider_config.py](../../src/infrastructure/provider_config.py), which reads `DATABASE_PROVIDER` and defaults to `snowflake`.

| # | Port | Factory | Snowflake implementation |
|---|---|---|---|
| 1 | `DatabaseClientProtocol` | `DatabaseClientFactory` | `databases/snowflake/snowflake_client.py` |
| 2 | `SqlDialectProtocol` | `SqlDialectFactory` | `databases/snowflake/snowflake_sql_dialect.py` |
| 3 | `SetupServiceProtocol` | `SetupServiceFactory` | `databases/snowflake/snowflake_setup_service.py` |
| 4 | `RBACExecutionGateway` | `RBACExecutionGatewayFactory` | `databases/snowflake/snowflake_rbac_execution_gateway.py` |
| 5 | `DatabaseRoleGateway` | (same factory as 4) | same class as 4 |

Ports 4 and 5 are declared in [domain/rbac/contracts.py](../../src/domain/rbac/contracts.py); ports 1–3 in [infrastructure/ports/](../../src/infrastructure/ports/).

---

## Step-by-step

### 1. Register the provider name

Add it to `PROVIDER_DISPLAY_NAMES` in [provider_config.py](../../src/infrastructure/provider_config.py). This one entry drives UI copy in both the React frontend and the Streamlit views — nothing else needs touching for naming.

```python
PROVIDER_DISPLAY_NAMES = {
    "snowflake": "Snowflake",
    "databricks": "Databricks",
    "postgres": "PostgreSQL",     # new
}
```

### 2. Implement the database client

Subclass `BaseDatabaseClient` ([databases/base_client.py](../../src/infrastructure/databases/base_client.py)) and implement `connect()` and `execute()`.

`execute(sql, params)` must return `(cursor, error)`. The cursor must support `fetchall()`/`fetchone()` returning either dict-like or positional rows — the repositories handle both.

**Paramstyle matters.** The dialect decides the placeholder; the client must bind it. Snowflake uses pyformat (`%s`), Databricks qmark (`?`), Postgres pyformat (`%s`).

If your client caches reads, the cache key must include the bound parameters. `SnowflakeClient._cacheable_params` shows the pattern; getting this wrong serves one query's rows for another's inputs.

Then add it to `DatabaseClientFactory.create()`.

### 3. Implement the SQL dialect

If your provider supports `MERGE`, subclass `BaseMergeSqlDialect` ([databases/base_sql_dialect.py](../../src/infrastructure/databases/base_sql_dialect.py)) and you may only need to declare three things:

```python
class PostgresSqlDialect(BaseMergeSqlDialect):
    provider = "postgres"

    TYPE_MAP = {
        ColumnType.STRING: "TEXT",
        ColumnType.BOOLEAN: "BOOLEAN",
        ColumnType.TIMESTAMP: "TIMESTAMP",
        ColumnType.JSON: "JSONB",
    }

    @property
    def placeholder(self) -> str:
        return "%s"
```

Snowflake and Databricks differ in only `placeholder`, `current_timestamp`, `json_payload_expression()` and `supports_constraints` — both files are under 25 lines.

**If your provider has no `MERGE`** (older Postgres, MySQL), implement `SqlDialectProtocol` directly and express the upserts natively — `INSERT ... ON CONFLICT DO UPDATE` for Postgres, `INSERT ... ON DUPLICATE KEY UPDATE` for MySQL. Everything else in the base class carries over.

Then add it to `SqlDialectFactory.create()`.

Two rules the base class enforces, and yours must too:

- **Values are always bound, never interpolated.** The contract tests assert this with injection strings.
- **Identifiers are validated, never escaped.** Table and column names cannot be parameters, so `sql_identifiers.validate_identifier` checks them instead. Same for SQL keywords like privileges.

### 4. Implement the setup service

Subclass `BaseSetupService` ([databases/base_setup_service.py](../../src/infrastructure/databases/base_setup_service.py)) and implement the four stage checks plus `create_database_and_schema()` and `create_control_tables()`.

You should not need to write DDL. The control schema is declared as data in [control_schema_spec.py](../../src/infrastructure/persistence/control_schema_spec.py) — 59 tables — and `AutoInitializer.build_statements()` renders it through your dialect. If your `TYPE_MAP` is right, the DDL is generated for you.

Then add it to `SetupServiceFactory.create()`.

### 5. Implement the RBAC gateways

This is where the real thinking is. Implement both `RBACExecutionGateway` (account roles, grants, hierarchy) and `DatabaseRoleGateway` (database-scoped roles, object grants, catalog reads) — the Snowflake class implements both together.

`DatabaseRoleGateway`'s `sql_*` methods return statement text rather than executing it, because the deployment plan is shown to users as a preview before being applied. Preserve that.

### 6. Wire nothing else

Both DI containers ([application/container.py](../../src/application/container.py), [api/container.py](../../src/api/container.py)) already route through the factories with no hardcoded provider. Repositories take `DatabaseClientProtocol`. The domain layer contains no SQL. If you find yourself editing a container, a repository or a domain service to add a provider, something has leaked — fix the leak instead.

### 7. Make the contract tests pass

[tests/unit/test_provider_contracts.py](../../tests/unit/test_provider_contracts.py) drives every provider through the same assertions. Add your provider to its `PROVIDERS` list and make them pass. They check:

- every port member is implemented
- the provider name is declared consistently across client, dialect, setup service and gateway
- **no mutation reports success without a connection** — raising is allowed, returning `True` is not
- statement builders return non-empty text or raise `NotImplementedError`
- reads return their declared collection type and never raise
- builders reject injection in identifiers
- both dialects expose an identical capability surface

Also add your provider to the parameterised lists in [test_sql_dialect_statements.py](../../tests/unit/test_sql_dialect_statements.py) and [test_schema_provisioning.py](../../tests/unit/test_schema_provisioning.py).

---

## The honesty rule

**Reads degrade, writes refuse.**

A partially-implemented provider must never report success for work it did not do. The Databricks placeholder (`databases/databricks/`) follows this and is the reference. Its client, dialect and setup service exist, but its RBAC gateway refuses all mutations until the Unity Catalog mapping is designed:

| Operation | Unimplemented behaviour |
|---|---|
| Mutations (`create_account_role`, `grant_role_to_user`, …) | `raise NotImplementedError` |
| Statement builders (`sql_*`) | `raise NotImplementedError` |
| Reads (`list_databases`, `get_provider_roles`, …) | return `[]` / `{}` / `False` |
| `client.execute` | return `(None, "<explanation>")` |
| `client.connect` / `is_configured` | return `False` |
| Setup stages | `complete: False`, `completion_pct: 0` |

Reads degrade so status and diagnostic screens render "nothing found" rather than crashing. Writes refuse so nothing silently no-ops.

This is not pedantry. The original Databricks stub returned `True` from every mutation and reported setup 100% complete, which is worse than having no provider at all — it looks like it works.

---

## Per-provider notes

### Databricks / Unity Catalog

**The blocker is conceptual, not technical.** Unity Catalog has no equivalent of Snowflake database roles; it governs access through catalog and schema grants to *groups*. So this is not a translation exercise — you must decide what InterLock's model means there:

- Does a `TEST_DB__DB_READER` database role become a group, a set of grants, or both?
- Where does the account-role hierarchy live? Unity Catalog groups can nest, but the semantics differ from role inheritance.
- Snowflake's `SHOW GRANTS ON` vs `SHOW GRANTS TO` distinction (grants *of* a role vs privileges *held by* it) has no clean parallel.

Until those are answered, keep the placeholder honest.

Mechanically: `MERGE` works on Delta tables, so the dialect largely carries over. Constraints are informational at best, hence `supports_constraints = False`. There is no `VARIANT`, so `ColumnType.JSON` maps to `STRING` and the repository parses it — already handled. Catalogs map to databases (`SHOW CATALOGS` rather than `SHOW DATABASES`).

### PostgreSQL

Probably the **easiest second provider** and a better first target than Databricks:

- Roles are first-class (`CREATE ROLE`, `GRANT role TO role`), and inheritance maps closely to Snowflake's
- `JSONB` maps to `ColumnType.JSON`
- Version 15+ supports `MERGE`; earlier versions need `INSERT ... ON CONFLICT`
- No database-scoped roles, so `DatabaseRoleGateway` needs a decision — schema-scoped roles are the natural analogue
- Databases are not cross-queryable, which affects the control schema's location; a schema within one database is the natural home
- `pg_catalog` / `information_schema` replace `SNOWFLAKE.ACCOUNT_USAGE`

### SQL Server

Roles and schema-scoped permissions map reasonably. `MERGE` is supported. `ColumnType.JSON` maps to `NVARCHAR(MAX)`. Database-scoped roles have a genuine analogue in database roles, making `DatabaseRoleGateway` more natural here than on Databricks.

---

## Verification checklist

Everything below was used to verify the Snowflake path and applies to any provider.

- [ ] `DATABASE_PROVIDER=<name>` — both containers construct without error
- [ ] `python -m pytest tests -q` — green, with your provider added to the contract tests
- [ ] `mypy src --ignore-missing-imports` — no new errors
- [ ] Validate generated DDL without writing: run each statement through `EXPLAIN` (or your provider's equivalent — `EXPLAIN` on Postgres, `EXPLAIN` on Databricks) and confirm it is accepted
- [ ] Read paths return real rows against a live instance
- [ ] Bound-parameter filtering works: a lookup for `x' OR 1=1 --` returns no match rather than every row
- [ ] Setup wizard reports honest progress — not 100% before provisioning has run

**Do not verify writes by writing to a real control table.** Render the statement and `EXPLAIN` it; that proves syntax, object references and parameter binding without mutating anything.

---

## Known traps

These cost time during the Snowflake work. Expect them.

1. **Not every control table has `UPDATED_AT`.** `RBAC_ROLE_BINDINGS` does not. `upsert_row`'s `touch_updated_at` is opt-in for exactly this reason — never infer it. Check the DDL for each table you touch.
2. **Bound parameters and read caches interact.** Passing params must not silently disable caching, and the cache key must include them.
3. **Identifiers cannot be bound.** Validate them. `ControlSchema.table()` and `validate_identifier()` exist for this.
4. **Column defaults cannot be bound either.** They are rendered into DDL from the schema declaration — the one legitimate place a quote-escape remains in the codebase.
5. **Two tables were declared by no one for a long time.** `GUARDRAIL_RULES` and `AUTO_REVOKE_CONFIG` existed in repository code but not in the DDL, so those features silently did nothing. If you add a repository, add its table to the spec — there is a test guarding this now.
6. **Mock doubles must match real contracts.** Test mocks whose `save(key, obj)` did not match the real `save(entity)` masked failures for a long time.
7. **`Result.is_success` is a method, not a property.** `assert result.is_success` is always truthy and asserts nothing. Call it.

---

## Related work still outstanding

| Item | Notes |
|---|---|
| Rename `snowflake_lock` / `UserSnowflakeConfig` | Persisted inside JSON payloads, so needs a data migration plus an API version bump. Tracked as step 10. |
| `health_checks/services.py` returns stubbed data | Six checks are placeholders with "in production, query ACCOUNT_USAGE…" comments. A feature gap, not a porting one — but a second provider would need its own implementations. |
| Multi-role / multi-filter RLS policies | Integration tests exist as pending specs, marked `xfail`. Unimplemented. |
| CLS audit attribution (`updated_by`) and `masked_columns` reporting | Pending specs, marked `xfail`. `created_by`, `granted_by` and `masking_rule_id` were added. |
| `RLSServiceAdapter` / `CLSServiceAdapter` | Unused in production and duplicate service logic rather than delegating, contradicting their own docstrings. Candidates for deletion. |

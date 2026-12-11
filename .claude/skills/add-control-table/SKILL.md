---
name: add-control-table
description: Add or change a control-layer table (the governance tables InterLock creates in the customer's database) via the declarative schema spec, including the safe way to evolve an existing table. Use whenever a feature needs new persisted data, a new column, or a changed table, or when editing control_schema_spec.py or a repository's table name. Changing an existing table can destroy customer data if done wrong, so use this skill before touching the spec.
argument-hint: "<TABLE_NAME> [new|add-column <COLUMN>]"
---

# Add or change a control table

Input: `$ARGUMENTS`. Control tables live in the customer's own platform account, so a mistake here ships to every install. The schema is declared once, as data, in `src/infrastructure/persistence/control_schema_spec.py` (`CONTROL_SCHEMA_SPEC`; model in `schema_model.py`). DDL is rendered per provider (Snowflake, Databricks) by the dialects; never write DDL by hand and never edit `setup_script.sql` for these tables.

## Decide first: new table, or change to an existing one?

| Change | Risk | How |
|---|---|---|
| **New table** | Safe: created if absent on the next initialization | Add a `TableSpec` (below) |
| **New field on a JSON-row table** (`RECORD_DATA`) | Safe: no schema change | Add the field to the DTO and the repository's `_to_dict`/`_from_dict`, defaulting it in `_from_dict` (`data.get("x", default)`) so old rows still load. **Prefer this.** |
| **New column on a typed table** | Existing installs have no such column | Declare it **nullable and NOT in `required_columns`**, and add a migration like the existing `add_column_if_missing` call in `SnowflakeSetupService.create_control_tables` (the `RBAC_ROLE_DEFINITIONS` case) |
| **Rename/remove/retype a column, or add a *required* column** | **Data loss.** `create_control_tables` finds the table failing `BootstrapValidator`, then rebuilds it with `CREATE OR REPLACE TABLE`, which drops every row | Don't. Add a new column and migrate; if truly unavoidable, stop and ask the user, and say that existing data is lost |

## New table: steps

1. **Spec**: add a `TableSpec` to `CONTROL_SCHEMA_SPEC.tables`, next to its feature's tables. Names are `AREA_THING` upper-case and must pass identifier validation. For the common JSON-row pattern copy `MONITORING_RBAC_DRIFT_FINDINGS`:
   `RECORD_ID` (STRING, primary key), `RECORD_DATA` (JSON, not null), `CREATED_AT` / `UPDATED_AT` (TIMESTAMP, default `SqlDefault.CURRENT_TIMESTAMP`), `required_columns=("RECORD_ID", "RECORD_DATA")`. Use real typed columns only when you must query, filter or join on them in SQL (see `RBAC_ROLE_DEFINITIONS`). Foreign keys use `ForeignKeySpec` and must reference declared tables/columns.
2. **Repository**: `GenericJsonRepository` subclass whose table-name constant equals the spec name exactly (`/add-backend-feature` generates this).
3. **Tests**: `tests/unit/test_schema_provisioning.py` already guards unique names, non-empty `required_columns` and FK targets for every spec; run it. If a repository depends on the table, add the name to its `test_declares_the_tables_repositories_depend_on` list. Add a repository round-trip test (`_to_dict` → `_from_dict`) with a fake client.
4. **Docs**: `docs/getting-started/ADDING_A_DATABASE_PROVIDER.md` states the table count (currently 59); update it.

## Verify

```bash
pytest tests/unit/test_schema_provisioning.py tests/unit -q -k "schema or provisioning or <area>"
```

`test_every_declared_table_renders_for_every_provider` renders every spec under both dialects; if a new `ColumnType` or default is involved, confirm both `snowflake` and `databricks` dialects handle it (`src/infrastructure/databases/*/`).

## Say it in the PR

State whether the change is new-table-only (safe), additive (migration included), or destructive, since the change deploys to customer accounts.

# Platform Expansion

**Purpose**: How InterLock extends beyond Snowflake to Databricks and other data platforms.

## Current state

- Provider selection is centralised in `resolve_provider()` ([provider_config.py](../../src/infrastructure/provider_config.py)), driven by the `DATABASE_PROVIDER` environment variable (default `snowflake`).
- **Snowflake** is the reference implementation (`src/infrastructure/databases/snowflake/`).
- **Databricks** is a placeholder (`src/infrastructure/databases/databricks/`: client, SQL dialect, setup service, RBAC gateway). It follows the "reads degrade, writes refuse" rule: RBAC mutations raise `NotImplementedError` until the Unity Catalog mapping (groups and catalog/schema grants rather than roles) is designed. Governance areas without a Databricks gateway fall back to `unsupported_user_governance_gateway.py`.
- Provider-specific code sits behind five seams: client, SQL dialect, setup service, RBAC execution gateway and role gateway. Domain and UI layers stay provider-neutral and take user-facing names from `PROVIDER_DISPLAY_NAMES`.

The step-by-step process for adding a provider, and the design questions to settle first, are in [ADDING_A_DATABASE_PROVIDER.md](../getting-started/ADDING_A_DATABASE_PROVIDER.md). That guide is the source of truth; this page only covers product-level intent.

## Principles

- **Demand-led.** Add a platform when a real customer needs it, so their requirements shape how InterLock's concepts (roles, grants, RLS, masking, SoD) map onto that platform.
- **Additive, not a rewrite.** Provider SQL is isolated and the control schema has a single source of truth.
- **Native to each platform.** Each provider runs inside the customer's own environment (for Snowflake, a Native App on SPCS) and uses customer-managed credentials.
- **Honest about parity.** Features a platform cannot support are reported as unsupported rather than faked.

## Candidate platforms

| Platform | Status | Notes |
| --- | --- | --- |
| Snowflake | Shipping | ACCOUNT_USAGE, ACCESS_HISTORY, Native App delivery |
| Databricks | Placeholder | Dialect, client and setup exist; RBAC mapping onto Unity Catalog is the open design question |
| PostgreSQL | Candidate | `pg_catalog` / `information_schema`; native RLS policies |
| SQL Server | Candidate | Named in the provider guide |
| Redshift, BigQuery | Longer term | Redshift needs system tables and S3-delivered logs; BigQuery uses IAM bindings and Cloud Logging |

## Cross-platform considerations

- **Identity and permission mapping:** define explicit mappings per platform (e.g. BigQuery IAM roles to canonical privileges) and document implicit grants.
- **Minimum grants:** document the least-privilege role each provider needs for read-only scanning.
- **Testing:** per-provider fixtures with known SoD violations and RLS policies; pilot with at least one customer per platform.
- **Compliance:** respect data residency and retention differences between platforms.

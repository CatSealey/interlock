# MVP Project Scope

This is a more realistic view of what it would take to get this product to a usable pilot state. I’ve based it on the current codebase rather than the original ambition of the full platform.

## Assumptions for a realistic MVP

- The MVP is a controlled pilot, not a full enterprise-grade governance suite.
- The focus is Snowflake-first, with basic provider abstraction already in place but not yet fully battle-tested.
- Deep compliance packaging, all integrations, advanced analytics, and broad multi-engine support are deferred.
- Delivery time includes implementation, validation, bug fixing, and basic operational hardening.

## Page-by-page realistic delivery estimate

| Page | Main features in scope | Realistic delivery estimate | Current code readiness | Estimated % complete |
|---|---|---:|---|---:|
| Home | Overview, onboarding, quick actions | 3-5 days | Good shell, limited dynamic readiness | 70% |
| RBAC Orchestration | Account roles, database roles, lifecycle provisioning, role mutation, drift, auto-revoke | 12-16 days | Strong foundational UI and backend structure, but several enforcement paths remain partially implemented | 55-60% |
| RLS and CLS Planner | RLS, CLS, tag-based DDM, policy review, coverage | 10-14 days | UI and domain modules exist, but policy execution and real-world validation are still incomplete | 40-45% |
| SoD Workspace | Conflict matrix, violation scanner, break-glass, audit | 8-12 days | Core concepts are modeled, but operational enforcement and end-to-end validation are still immature | 40% |
| Health Checks | Health dashboard, checks, remediation | 4-6 days | The page and use cases exist, but the workflow is not yet fully hardened | 50% |
| User Management | Provisioning, lifecycle, role assignment, identity basics | 6-8 days | Significant UI and backend scaffolding exists, but IdP integration and real provisioning flows are still partial | 50-55% |
| Auth and Network Security | Auth policies, network policies, service principals | 6-8 days | Conceptual modules are present, but real policy application and enforcement are not yet mature | 45% |
| Monitoring | Drift monitoring, task monitoring, alerts, ingestion, access history, notifications | 8-12 days | The monitoring domain has structure, but much of the telemetry logic is still conceptual or placeholder-driven | 35-40% |
| Integrations | Notifications, identity providers, credentials, keys, network rules, testing | 8-10 days | Strong UI surface exists, but real external integration wiring remains incomplete | 40% |
| Data Governance | Sensitivity labels, lineage, quality metrics, catalog | 6-8 days | The feature area is scaffolded but not yet fully operational | 35-40% |
| Migration Studio | Assessment, cleanup, import/normalize, staged execution | 6-8 days | The workflow exists at a planning level, but migration execution is not yet fully production-ready | 35-40% |
| Governance Templates | Templates and governance guides | 4-6 days | Content and workflow scaffolding are present, but it is still lightweight | 60% |
| Knowledge Base | Search and documentation reference | 2-3 days | Good basic experience already exists | 70% |
| Settings | Configuration and environment controls | 3-4 days | Basic configuration surface exists, but deeper policy and environment handling is still incomplete | 35% |

## Feature-by-feature breakdown

### 1. RBAC Orchestration
- Account role modeling and hierarchy visualization: 3-4 days
- Database role catalog and access mapping: 3-4 days
- Lifecycle provisioning and offboarding: 3-4 days
- Drift detection and remediation: 2-3 days
- Auto-revoke guardrails: 2-3 days

### 2. RLS and CLS Planner
- RLS policy builder: 3-4 days
- CLS and masking workflow: 3-4 days
- Tag-based DDM: 2-3 days
- Policy review and lifecycle: 2-3 days
- Coverage dashboard: 1-2 days

### 3. SoD Workspace
- Conflict matrix and rule definition: 3-4 days
- Violation scanning and remediation: 2-3 days
- Break-glass exceptions: 2-3 days
- Audit trail and reporting: 1-2 days

### 4. Monitoring
- Drift and access anomaly monitoring: 2-3 days
- Task and alert monitoring: 2-3 days
- Ingestion and access history telemetry: 2-3 days
- Notification routing and dashboards: 2-3 days

### 5. User Management and Identity
- User provisioning: 2-3 days
- User offboarding: 1-2 days
- Role assignment and approvals: 2-3 days
- Identity provider wiring: 1-2 days

### 6. Integrations and Security Controls
- Notification integrations: 2-3 days
- Identity provider integration: 2-3 days
- Credentials and secret handling: 2-3 days
- Network rules and testing: 2-3 days

## Revised total effort

| Scenario | Estimated effort | Rough delivery window |
|---|---:|---:|
| Solo engineer, production-pilot quality | 45-65 person-days | 9-13 weeks |

## What appears to be already implemented in the codebase

The current codebase already shows a meaningful amount of structural implementation:

- Page shells exist for all major product areas in [frontend/src/pages](frontend/src/pages).
- Domain use cases exist for RBAC, RLS, SoD, monitoring, user management, templates, integrations, data governance, migration, and health checks in [src/application](src/application).
- Repository and infrastructure layers exist for provider abstraction and setup in [src/infrastructure](src/infrastructure).
- The project also contains targeted tests and recent frontend/backend verification runs that passed, including TypeScript checks and a database adapter unit test run.

## Where the implementation still looks partial

The repo still shows clear signs of incompleteness in several important areas:

- Databricks RBAC execution is explicitly not implemented in [src/infrastructure/databases/databricks/databricks_rbac_execution_gateway.py](src/infrastructure/databases/databricks/databricks_rbac_execution_gateway.py).
- Some guardrail and monitoring logic still contains placeholder branches in [src/domain/rbac/guardrail_service.py](src/domain/rbac/guardrail_service.py) and [src/application/monitoring_use_cases.py](src/application/monitoring_use_cases.py).
- Several user provisioning and lifecycle flows still contain placeholder comments for external IdP/API calls in [src/presentation/views/user_management/user_provisioning.py](src/presentation/views/user_management/user_provisioning.py).

## Recommendation

For a realistic MVP, the best path is to focus first on:

1. RBAC Orchestration
2. User Management
3. RLS and CLS Planner
4. SoD Workspace
5. Basic Monitoring

That sequence gives the clearest path to a valuable pilot without overcommitting to the full breadth of the product vision.

> Completion percentages above are heuristic and should be treated as implementation-readiness estimates rather than confirmed production readiness. They are based on repository evidence, current placeholder areas, and the fact that some flows remain unverified in a real-world environment.

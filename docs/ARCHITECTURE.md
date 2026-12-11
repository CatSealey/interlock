# Architecture

This document describes the architecture of the current InterLock repository and the intended direction for a production-ready evolution.

## Current Architecture

InterLock is a FastAPI backend (`src/api/`) serving a React + TypeScript frontend (`frontend/`). The legacy Streamlit application has been removed. In production a single container runs the API and serves the built React app from the same origin.

### Entry points

- `src/api/main.py` is the FastAPI entry point (run with `python -m src.api.main`, or `uvicorn src.api.main:app` in the container). When a frontend build exists (`frontend/dist`, or `FRONTEND_DIST`), it also serves the SPA with an `index.html` fallback for client-side routes; API paths still return JSON 404s.

### UI layer

- `frontend/src/` contains the React/TypeScript UI (pages, components, hooks, services) that consumes the FastAPI backend: Home (setup wizard), RBAC, FGAC, SoD, Health Checks, User Management, Auth & Network, Monitoring, Integrations, Data Governance, Migration Studio, Governance Templates, Knowledge Base and Settings.
- The page and tab list that drives feature-visibility settings is the static config in `src/domain/settings/pages_config.py`.

### Application and domain layers

- `src/application/` contains use cases; `src/api/container.py` wires services and repositories for the FastAPI app.
- `src/domain/` contains service, model, validator, and contract modules grouped by governance domain.
- `frontend/src/components/` contains reusable UI components used by page-level workflows.

### Infrastructure and persistence

- `src/infrastructure/` contains repository implementations, the audit logger, and the multi-provider database abstraction (`src/infrastructure/databases/`, `src/infrastructure/provider_config.py`) with a Snowflake implementation and a Databricks placeholder (reads degrade, writes refuse until its access model is mapped).
- Repositories persist to control tables in a governance database/schema in the customer's platform account, created by the Setup Wizard from the declarative spec in `src/infrastructure/persistence/control_schema_spec.py`.

## Current Runtime Model

- The app is designed to remain usable even without a live Snowflake connection, using mock-friendly repositories and services.
- A FastAPI service (`src/api/`) and a database provider abstraction now exist; a durable Postgres-backed persistence layer and a full Snowflake control-plane execution backend are still not implemented.

## Current Strengths

- Clear separation between UI, domain logic, application wiring, and infrastructure adapters
- Consistent service-oriented structure across governance domains
- Good prototype shape for demonstrating workflows and validating product scope
- Built-in knowledge-base and documentation surfaces inside the app

## Current Limitations

- No durable multi-user persistence layer in this repository
- No production deployment stack committed here
- No multi-tenant isolation model implemented in code
- Live Snowflake integration is not the main validated execution path today

## Target Evolution

The target production architecture remains reasonable, but it should be described as a roadmap rather than current state.

### Likely next architectural steps

1. Replace session-state persistence with a durable operational store, likely Postgres.
2. Add a service/API layer for asynchronous jobs, integrations, and external automation.
3. Introduce a Snowflake connector and scheduled ingestion model for metadata and findings.
4. Harden deployment with CI/CD, containerization, monitoring, and secrets management.
5. Add a clear tenancy model if the product moves toward customer-managed SaaS or hosted multi-customer operation.

## Repository Structure

```text
.
├── src/
│   ├── api/               # FastAPI app (entry point: src/api/main.py)
│   ├── application/
│   ├── domain/
│   └── infrastructure/
├── frontend/              # React + TypeScript app served against src/api
├── tests/
├── docs/                  # Tracked engineering documentation (this folder)
└── Documentation/         # Gitignored internal/commercial material
```

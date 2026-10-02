# Architecture

This document describes the architecture of the current InterLock repository and the intended direction for a production-ready evolution.

## Current Architecture

InterLock is now a hybrid of two front ends over one Python backend: an original Streamlit application (`interlock.py` + `pages/`), and a newer FastAPI + React stack (`src/api/` + `frontend/`) that is where active feature development happens. Both front ends share the same `src/domain`, `src/application`, and `src/infrastructure` layers.

### Entry points

- `interlock.py` configures Streamlit, loads branding and theme helpers, initializes the application container, and dynamically registers all page files under `pages/`.
- `src/api/main.py` is the FastAPI entry point (run with `python -m src.api.main`), backing the React frontend in `frontend/`.

### UI layer

- `pages/` contains the original Streamlit operator-facing workspaces (Home, RBAC Orchestration, RLS planning, SoD, health checks, user management, auth/network security, monitoring, integrations, data governance, migration, governance templates, knowledge base, settings).
- `frontend/src/` contains the React/TypeScript UI (pages, components, hooks, services) that consumes the FastAPI backend and is the primary surface for new feature work.

### Application and domain layers

- `src/application/` contains use cases and the dependency-injection container (`src/application/container.py`); `src/api/container.py` provides the equivalent wiring for the FastAPI app.
- `src/domain/` contains service, model, validator, and contract modules grouped by governance domain.
- `src/ui/components/` (Streamlit) and `frontend/src/components/` (React) contain reusable UI components used by page-level workflows.

### Infrastructure and persistence

- `src/infrastructure/` contains repository implementations, the audit logger, and the multi-provider database abstraction (`src/infrastructure/databases/`, `src/infrastructure/provider_config.py`) that currently ships a Snowflake implementation.
- The Streamlit pages still use `StreamlitStateStore` (`st.session_state`) as a backing store for parts of the app; the FastAPI/React stack talks to the repository layer directly.
- Session-state persistence is not a substitute for a durable operational database.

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
├── interlock.py          # Streamlit entry point
├── pages/                # Streamlit pages
├── src/
│   ├── api/               # FastAPI app (entry point: src/api/main.py)
│   ├── application/
│   ├── domain/
│   ├── infrastructure/
│   ├── presentation/
│   └── utils/
├── frontend/              # React + TypeScript app served against src/api
├── tests/
├── docs/                  # Tracked engineering documentation (this folder)
└── Documentation/         # Gitignored internal/commercial material
```

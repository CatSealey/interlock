---
name: repo-map
description: Compact map of the InterLock repo (layers, wiring points, canonical reference features, commands). Use at the start of any task that touches this codebase, before searching or exploring, so you can go straight to the right files.
---

# InterLock repo map

Read this instead of exploring. Open only the files named here that your task needs.

## Backend (`src/`, Python 3.11+, FastAPI)

Dependencies point inward: `api` → `application` → `domain` ← `infrastructure`.

| Layer | Path | Holds | Must NOT |
|---|---|---|---|
| Domain | `src/domain/<area>/` | `contracts.py` (DTOs + repository `Protocol`s), `services.py`, `validators.py`; shared `core/` (`Result`, `AppError`s, pagination) | import `infrastructure` or `api`; catch bare `Exception` |
| Application | `src/application/<area>_use_cases.py` | `XRequest` / `XResponse` dataclasses + `XUseCase.execute()`; depend on service `Protocol`s | hold business rules |
| Infrastructure | `src/infrastructure/<area>/` | repositories (`GenericJsonRepository` subclasses), executor/gateway factories; provider code under `databases/{snowflake,databricks}` | leak driver exceptions: translate to `AppError` with `raise ... from err` |
| API | `src/api/v1/<area>/` | thin `router.py` (+ `schemas.py`), no `try/except`; use `result_http.unwrap/require` | contain logic |

Wiring points (every new service touches all three):
1. `src/api/container.py` – construct repository + service in `Container.__init__`
2. `src/api/dependencies.py` – `async def get_<x>_service()` returning it from the container
3. `src/api/main.py` – import the router package in `from src.api.v1 import (...)` and `application.include_router(...)`

New control table → add a `TableSpec` to `src/infrastructure/persistence/control_schema_spec.py` (single source of truth; DDL is rendered per provider; `tests/unit/test_schema_provisioning.py` validates it). Do not hand-write DDL.

Errors: domain returns `Result.ok/fail` for expected failures; `src/api/v1/result_http.py` converts to `AppError` subclasses; `src/api/error_handlers.py` renders the envelope `{"error": {"code","message","details"}}`. Raise `AppError` subclasses from `src/domain/core/exceptions.py`.

Provider abstraction: `DATABASE_PROVIDER` (default `snowflake`), resolved in `src/infrastructure/provider_config.py`. Provider-specific SQL lives only in the dialect classes. See `docs/getting-started/ADDING_A_DATABASE_PROVIDER.md`.

## Frontend (`frontend/src/`, React 18 + TS + Vite + React Query + Tailwind)

Per feature, one file in each: `types/<x>.ts` → `services/<X>Service.ts` (extends `BaseApiService`) → registered in `contexts/ServiceContext.tsx` → `api/query-keys/<x>.ts` (re-exported from `api/query-keys/index.ts`) → `hooks/use<X>.ts` → `components/<x>/...` → thin `pages/<X>.tsx` → route in `App.tsx` (lazy import) → entries in `config/navigation.ts` and `config/features.ts`.

Page/tab visibility is driven by `src/domain/settings/pages_config.py` (`PAGES_CONFIG`; ids like `7_Monitoring`) – a new page or tab must be added there too, and the id must match the frontend config.

Use shared primitives from `components/ui/` (`StandardCard`, `PageHeader`, `Button`, `Table`, `Select`, `Modal`, `Tabs`, `Badge`, `Input`); never hand-roll headers, buttons or dropdowns. Path alias `@/` = `frontend/src/`.

## Canonical references (copy their shape, don't invent)

- Newest backend style (schemas.py + `result_http`, AppError boundary): `src/api/v1/health_checks/`, `src/domain/health_checks/`
- Largest multi-tab feature: Monitoring – `src/domain/monitoring/`, `src/application/monitoring_use_cases.py`, `src/api/v1/monitoring/` (sub-router composition in `router.py`), `frontend/src/pages/Monitoring.tsx`, `frontend/src/components/monitoring/`
- Repository: `src/infrastructure/monitoring/rbac_drift_repository.py`
- Backend tests: `tests/unit/{services,use_cases,api}/`; builders `tests/fixtures/builders.py`; mocks `tests/mocks/`
- Frontend tests: `frontend/tests/{pages,components,services}/` (mirror `src/`)

Note: older Monitoring routers still use `HTTPException` + `result.success`; new code should follow the `health_checks` pattern (`unwrap`/`require`, no try/except).

## Commands

```bash
pytest tests/unit/path/test_x.py -q      # narrow first; full suite only before PR
ruff check <paths>                       # line length 100
cd frontend && npx vitest run tests/path # narrow first
cd frontend && npm run lint && npm test && npm run build
python -m src.api.main                   # API on :8000, docs at /docs
cd frontend && npm run dev               # SPA, proxies /api to :8000
```

Related skills: `/refactor-safely` for restructuring code, `/add-control-table` for any control-table change.

## Gotchas that have bitten before

- **CI and the Docker image run Python 3.11; local dev may be 3.13.** Never put a line break inside the `{}` of a single-quoted f-string (3.12+ only); `ruff check` (target py311) catches it, `pytest` on 3.13 will not.
- **Lint config lives in `pyproject.toml`:** line length 100; complexity limits 20 branches / 80 statements / 8 returns. When a function exceeds them, extract private helpers rather than raising the limits.
- **Type checking is by Pylance/pyright in editors, not CI.** After extracting a helper, pass narrowed values (e.g. a checked `database_name: str`) as arguments; re-reading an `Optional` attribute inside the helper loses the narrowing.
- **Suppressions** need a reason comment: `# pylint: disable=<rule>` for pylint, `# noqa: <code>` only for rules ruff actually enables (e.g. `SLF001` is not enabled, so that noqa does nothing).
- Tests that build a real service from partial fakes: annotate the fake `Any` (`repo: Any = _FakeRepo()`), since the fake deliberately implements only what is used.

## Token-saving habits for this repo

- Run the narrowest test/lint command that covers your change; widen once at the end (`/pre-pr-check`).
- Use the scaffold scripts in `add-backend-feature` / `add-frontend-page` rather than writing boilerplate by hand.
- Don't read `container.py` (580 lines) or `dependencies.py` whole: grep for the neighbouring service and insert next to it.
- Don't read `docs/features/**` unless the task is about that feature's spec; they are long, AI-generated reference material.

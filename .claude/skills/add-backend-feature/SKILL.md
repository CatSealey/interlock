---
name: add-backend-feature
description: Scaffold and wire a new backend feature area (domain service, use cases, repository, API router, tests) following the repo's layered architecture. Use when adding a new service/area under src/, not when adding one endpoint to an existing area (use add-api-endpoint for that).
argument-hint: "<area_snake_case> <EntityPascalCase>"
allowed-tools: Bash(python .claude/skills/add-backend-feature/scaffold_backend.py *), Bash(pytest *), Bash(ruff *)
---

# Add a backend feature area

Arguments: `$ARGUMENTS` (area in snake_case, e.g. `access_reviews`; entity in PascalCase, e.g. `AccessReview`). If missing, ask for them, nothing else.

## 1. Generate the boilerplate (one command, don't hand-write it)

```bash
python .claude/skills/add-backend-feature/scaffold_backend.py <area> <Entity> --dry-run   # preview
python .claude/skills/add-backend-feature/scaffold_backend.py <area> <Entity>             # write
```

It creates, never overwriting existing files:

- `src/domain/<area>/{__init__,contracts,services,validators}.py`: DTO, repository `Protocol`, service returning `Result`
- `src/application/<area>_use_cases.py`: Request/Response/UseCase for list + get
- `src/infrastructure/<area>/<entity>_repository.py`: `GenericJsonRepository` subclass
- `src/api/v1/<area>/{__init__,router,schemas}.py`: thin router using `result_http`
- `tests/unit/{services,use_cases,api}/test_<area>_*.py`: passing starter tests

## 2. Do the wiring the script prints (it cannot safely edit these)

Insert next to the neighbouring entries; grep, don't read whole files:

1. `src/infrastructure/persistence/control_schema_spec.py`: add a `TableSpec` for the new control table (copy the `MONITORING_RBAC_DRIFT_FINDINGS` block). The table name in the repository must match. For anything beyond a plain new table (new column on an existing table, JSON fields, destructive changes) follow `/add-control-table`.
2. `src/api/container.py`: import the repository and service; construct them in `Container.__init__` (repository after `self.database_client` exists; service after its dependencies).
3. `src/api/dependencies.py`: add `async def get_<area>_service()`.
4. `src/api/main.py`: add `<area>` to the `from src.api.v1 import (...)` list and `application.include_router(<area>.router)`.
5. If the feature is a new page/tab: `src/domain/settings/pages_config.py` (`PAGES_CONFIG`), then use `/add-frontend-page`.

## 3. Replace the placeholders, then verify

The scaffold uses a minimal DTO (`id`, `name`, `description`). Replace with real fields in `contracts.py`, the repository `_to_dict/_from_dict`, `schemas.py`, and the tests, then add real business rules and validation in `services.py` / `validators.py`.

```bash
pytest tests/unit -q -k <area>
ruff check src/domain/<area> src/application src/infrastructure/<area> src/api/v1/<area> tests
```

## Rules to uphold (reviewers check these)

- Layer direction: domain never imports infrastructure/api. Use cases depend on service `Protocol`s, not concrete services.
- Expected failures → `Result.fail([...])`; never `raise` for business rules and never catch bare `Exception` in domain/API. Infrastructure translates driver errors to `AppError` (`raise ... from err`).
- Routers: no logic, no `try/except`; delegate to the service/use case and `unwrap`/`require`.
- Every new class/function has a docstring (the team's editors run pylint and Pylance, which flag missing ones). Type new protocol methods fully (`-> Result[...]`); an untyped `...` stub is inferred as returning `None` and breaks pyright at every call site.
- Fix lint root causes. A suppression needs a comment saying why it is unavoidable.
- Don't add abstractions, config or error handling for cases that can't happen.
- Finish with `/write-tests` coverage check, `/update-docs`, then `/pre-pr-check`.

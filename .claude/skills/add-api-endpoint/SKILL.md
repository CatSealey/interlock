---
name: add-api-endpoint
description: Add one endpoint to an existing backend area end to end (domain service method, use case, router + schema, frontend service method, hook, query key, tests). Use for incremental API work in an area that already exists; use add-backend-feature when the area itself is new.
argument-hint: "<area> <METHOD> <path> <short description>"
---

# Add an endpoint to an existing area

Input: `$ARGUMENTS`. Resolve the area's files with the map below; don't explore.

## Where each piece goes (area = `<a>`)

| Step | File | Pattern |
|---|---|---|
| 1. Domain method | `src/domain/<a>/…service.py` (+ `contracts.py` for new DTO / repository method, `validators.py` for input rules) | returns `Result.ok/fail`; no `try/except Exception` |
| 2. Service contract | `src/domain/<a>/service_contracts.py` or `contracts.py` (the `*ServiceProtocol`) | add the method signature so use cases/tests can stub it |
| 3. Use case | `src/application/<a>_use_cases.py` | `XRequest`, `XResponse`, `XUseCase.execute()`; copy a neighbour |
| 4. Repository (only if new persistence) | `src/infrastructure/<a>/…_repository.py`; new table → `control_schema_spec.py` | |
| 5. Schema | `src/api/v1/<a>/schemas.py` (Pydantic, `Field` constraints for validation) or router-local model in older areas | |
| 6. Route | `src/api/v1/<a>/…router.py` | thin; `Depends(get_<x>_service)`; `unwrap`/`require` from `src/api/v1/result_http.py`; raise `AppError` subclasses; no `try/except` |
| 7. Frontend type | `frontend/src/types/<a>.ts` | mirrors the Pydantic schema |
| 8. Frontend service | `frontend/src/services/<A>Service.ts` | one method per endpoint via `this.get/post/put/patch/delete` |
| 9. Query key | `frontend/src/api/query-keys/<a>.ts` | queries only |
| 10. Hook | `frontend/src/hooks/use<A>.ts` | `useQuery` for GET; `useMutation` + `invalidateQueries` for writes |

If the endpoint is backend-only (no UI yet), stop after step 6.

## Rules

- HTTP semantics: 404 via `require(...)`/`ResourceNotFoundError`, 422 via `unwrap_validated`, 400 via `unwrap`. Don't invent status codes inline.
- Paginated lists: use `PageRequest`/`Page` from `src/domain/core/pagination.py`; the API returns the array body plus an `X-Has-More` header and the frontend uses `getPaged` (see the monitoring `tasks` endpoint).
- Mutating operations on grants/roles/policies write an audit record through the `AuditLogger` dependency; follow the nearest sibling mutation.
- Anything that executes DDL against the customer's platform goes through the provider gateway/dialect (never inline SQL in a service or router).
- Keep the router diff small; if you're writing logic in it, move it to the service.

## Tests (add all that apply; see `/write-tests`)

1. Service: success + each `Result.fail` branch → `tests/unit/services/test_<a>_service.py`
2. Use case: success/failure mapping → `tests/unit/use_cases/test_<a>_use_cases.py`
3. Router: call the route function directly with a stub service (`asyncio.run`), assert returned body / raised `AppError` → `tests/unit/api/`
4. Frontend service method with `vi.spyOn(apiClient, ...)`, hook consumers via the panel tests

Run narrowly: `pytest tests/unit -q -k <a>`; `cd frontend && npx vitest run tests/<path>`. Then `/update-docs` and `/pre-pr-check`.

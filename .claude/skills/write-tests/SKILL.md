---
name: write-tests
description: Where and how to write backend (pytest) and frontend (vitest) tests in this repo, which fixtures/builders/mocks to reuse, and how to run only the relevant tests cheaply. Use whenever adding or changing behaviour, or when asked to add test coverage.
argument-hint: "[file-or-area-under-test]"
---

# Writing tests here

Target: `$ARGUMENTS` (if empty, tests for the current uncommitted change: `git diff --name-only HEAD`).

## Backend (pytest, `tests/`)

| What you changed | Test goes in | Style |
|---|---|---|
| Domain service / validator | `tests/unit/services/test_<area>_service.py` (or `tests/unit/test_<thing>.py` for standalone modules) | in-memory fake repositories, no network |
| Use case | `tests/unit/use_cases/test_<area>_use_cases.py` | stub service returning `Result.ok/fail` |
| API route | `tests/unit/api/test_<area>_router.py` | import the router module, call the route coroutine directly with `asyncio.run`, pass a stub/fake service; assert body or `pytest.raises(AppError subclass)` |
| Repository / provider SQL | `tests/unit/adapters/`, `tests/unit/test_sql_dialect_statements.py` | assert generated SQL strings; never connect to a platform |
| Multi-step workflows across services | `tests/integration/` | fakes wired together |
| Planner / RLS-CLS feature flows | `tests/feature/` | see `tests/feature/test_rls_cls_planner.py` |

Reuse before writing new helpers:
- `tests/fixtures/builders.py`: fluent builders (e.g. `RLSPolicyBuilder`) for domain objects
- `tests/fixtures/shared_fixtures.py`: registered globally via the root `conftest.py` (`pytest_plugins`); fixtures need no import
- `tests/mocks/`: `BaseMock` (call recording), mock repositories/loggers/validators
- `tests/unit/conftest.py`: `BaseTestCase` (`cleanup_mocks`)

Rules:
- Never hit a real Snowflake/Databricks connection; every external call is faked at the `DatabaseClientProtocol` / gateway seam.
- Cover each `Result.fail` branch and the validation edges, not just the happy path. One behaviour per test, named for the behaviour.
- `redefined-outer-name` is disabled for fixtures, but don't add other suppressions without a comment.
- A bug fix starts with a failing regression test.

## Frontend (vitest + Testing Library, `frontend/tests/` mirrors `frontend/src/`)

- Panels/components: `tests/components/<feature>/<X>.test.tsx` and a separate `<X>.error.test.tsx` for the error state; mock the hook module: `vi.mock('@/hooks/use<X>', () => ({ useThing: () => ({ data, isLoading: false, error: null }), useMutationThing: () => ({ mutate: vi.fn(), isPending: false }) }))`. Use `vi.hoisted` when a test must change the mocked value per case.
- Pages: `tests/pages/<X>.test.tsx` is a smoke test only (renders without crashing). Mock every hook the page tree imports; assert on level-1 heading (`getByRole('heading', { level: 1, … })`) since cards also render headings.
- Services: `tests/services/<X>Service.test.ts` with `vi.spyOn(apiClient, 'get')`, assert URL + params and response mapping.
- Query by role/text, not class names or test ids unless unavoidable.

## Refactoring code that has no tests

Write characterization tests first: pin current behaviour (return values, error strings, call order, and for SQL-building code the exact statements executed) through the public entry point, and confirm they pass on the **unrefactored** code before changing anything. To prove the tests describe the original rather than the refactor, extract the original into a scratch dir (`git archive HEAD | tar -x -C <scratch>`), copy the new tests in, and run them there. Then refactor and re-run.

## House style for new tests (pylint/pyright are run in editors)

- A one-line docstring on every test, helper and fake method.
- Fakes that mirror a real signature keep unused parameters: add a file-level `# pylint: disable=unused-argument` plus a comment saying why. Same for deliberately calling a private method (`protected-access`) when it is the unit under test.
- Assert on `result.value`/`response.errors` only after narrowing (`assert result.value is not None`); both are Optional.

## Run only what matters (cheap)

```bash
pytest tests/unit/services/test_x.py -q                 # one file
pytest tests/unit -q -k "keyword"                         # by name
pytest --lf -q                                            # only last failures
cd frontend && npx vitest run tests/components/<feature>  # one folder
cd frontend && npx vitest run -t "test name"
```

The whole backend suite takes ~2s and vitest ~5s, so a full run once before finishing is fine (`/pre-pr-check`); don't paste green output back into context.

---
name: add-frontend-page
description: Scaffold and wire a new frontend page or feature slice (types, service, query keys, hook, panel component, thin page, tests) following the repo's React conventions. Use when adding a new page or a new data-backed panel in frontend/; for a new tab on an existing page, generate the slice and wire only the panel into that page's tab list.
argument-hint: "<feature-kebab-case> [--api-path /api/v1/x]"
allowed-tools: Bash(python .claude/skills/add-frontend-page/scaffold_frontend.py *), Bash(npx vitest *), Bash(npx tsc *), Bash(npx eslint *)
---

# Add a frontend page / feature slice

Argument: `$ARGUMENTS` (kebab-case feature, e.g. `access-reviews`). If missing, ask for it, nothing else.

## 1. Generate the boilerplate (one command)

```bash
python .claude/skills/add-frontend-page/scaffold_frontend.py <feature> --dry-run   # preview
python .claude/skills/add-frontend-page/scaffold_frontend.py <feature>             # write
```

Creates (all under `frontend/`, not the backend `src/`): `frontend/src/types/<x>.ts`, `frontend/src/services/<X>Service.ts`, `frontend/src/api/query-keys/<x>.ts`, `frontend/src/hooks/use<X>.ts`, `frontend/src/components/<x>/<X>Panel.tsx`, `frontend/src/pages/<X>.tsx`, plus starter tests in `frontend/tests/{components,pages,services}/`, all passing and type-clean.

## 2. Do the wiring the script prints

It lists exact snippets for: query-keys `index.ts` export, `ServiceContext.tsx` (import, `ServiceRegistry` field, instance in `useMemo`), `App.tsx` lazy import + `<Route>`, `config/navigation.ts`, `config/features.ts`, and `src/domain/settings/pages_config.py`. The page id (e.g. `14_AccessReviews`) must be identical across navigation, features and `pages_config.py`.

## 3. Replace the placeholders

Replace the placeholder `Item` type with the real API schema (field names mirror the backend DTO/Pydantic schema, snake_case), add real columns/actions, add mutation hooks with `queryClient.invalidateQueries`, and update tests to match.

## Conventions (reviewers check these)

- Pages are thin orchestrators (header + tab state only). Logic and rendering live in `components/<feature>/`, mirroring `rbac/` and `monitoring/`.
- Reuse `components/ui/` primitives: `PageHeader`, `StandardCard`, `Button`, `Table`, `Select`, `Modal`, `Tabs`, `Badge`, `Input`. No hand-rolled headers, buttons or dropdowns.
- Loading/error/empty UI: `LoadingState`/`ErrorState`/`EmptyState` from `components/monitoring/shared/QueryStates`.
- Components never call axios; they use hooks → `useServices()` → service classes extending `BaseApiService`. Query keys come from a key factory, never inline arrays.
- Multi-tab pages: tab visibility respects `useSettings()` page config (see `pages/Monitoring.tsx`).
- Avoid `any` (the repo has a lint backlog; don't add to it). Imports use the `@/` alias.
- A tab/page/panel needs at least a render test and an error-state test; mock the hook module with `vi.mock('@/hooks/use<X>')` (see `frontend/tests/components/monitoring/rbac-drift/`).

## Verify (narrow)

```bash
cd frontend
npx vitest run tests/components/<feature> tests/pages/<X>.test.tsx tests/services/<X>Service.test.ts
npx tsc --noEmit && npx eslint <your new/changed files> --ext ts,tsx --max-warnings 0
```

Finish with `/update-docs` and `/pre-pr-check`.

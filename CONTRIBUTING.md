# Contributing

This is an internal, proprietary codebase (see [LICENSE](LICENSE)) — this guide is for InterWorks contributors working in this repository.

## Before you start

- Architecture notes and getting-started guides live in [`docs/`](docs/README.md), tracked as part of this repository. Internal-only business material (sales/pricing, roadmap, detailed feature-reference specs) is kept in a local `Documentation/` folder, which is intentionally excluded from this repository (see `.gitignore`). Check with the team for access if you need it.
- Backend logic is organized by layer under `src/` — domain services, application use cases, and infrastructure gateways are kept separate; keep new code in the layer it belongs to rather than mixing concerns.
- Frontend work should reuse the shared UI primitives in `frontend/src/components/ui/` (`StandardCard`, `Button`, `Select`, etc.) rather than hand-rolling headers, buttons, or dropdowns — consistency across pages depends on this.

## Branching

This repo flows `feat/*`/`fix/*` → `dev-layer` → `main`; see [README.md — Branching & Deployment](README.md#branching--deployment) for how each maps to a deploy.

- Branch from `dev-layer`, not `main`.
- Use a descriptive branch name prefixed by type: `feat/user-management`, `fix/rls-dry-run-crash`.
- Open the PR against `dev-layer`. Merging there deploys to the Development Snowflake environment automatically — verify the change there before it goes to `main`.
- Only promote `dev-layer` → `main` once it's been verified in dev; that merge deploys straight to Production.

## Making changes

- Backend logic lives in `src/` (`domain/`, `application/`, `infrastructure/`, `api/`); Streamlit pages in `pages/` should stay thin and delegate to `src/`.
- Frontend logic lives in `frontend/src/`; page components under `frontend/src/pages/` should stay thin orchestrators that delegate to `frontend/src/components/<page>/` folders, mirroring the existing `rbac/`/`fgac/` structure.
- Prefer fixing root causes over suppressing linter/type-checker warnings. A suppression is only acceptable when it's genuinely unavoidable, and must include a comment explaining why.
- Don't add abstractions, error handling, or config for cases that can't happen — match the scope of the change to the task.

## Before opening a pull request

Run the relevant checks locally:

```bash
# Backend
pytest
ruff check .

# Frontend
cd frontend
npm run lint
npm test
npm run build   # tsc --noEmit, effectively, plus the production build
```

All of the above must pass cleanly before requesting review.

## Pull requests

- Keep PRs focused on one change/feature — avoid bundling unrelated refactors.
- Write a PR description that explains *why* the change was made, not just what changed.
- Link any relevant issue, ticket, or Documentation page.

## Reporting bugs

Open an issue in this repository describing:
- Steps to reproduce
- Expected vs. actual behavior
- Environment (Snowflake provider vs. Databricks, browser, Python/Node version if relevant)

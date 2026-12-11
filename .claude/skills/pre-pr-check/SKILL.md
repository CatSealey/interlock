---
name: pre-pr-check
description: Run the repo's pre-PR quality gate (pytest, ruff, tsc, vitest, eslint, optional build) with terse output and report only what failed. Use before committing/opening a PR, or when asked "is this ready?" / "run the checks".
argument-hint: "[--wip] [--backend] [--frontend] [--build] [--all-lint]"
allowed-tools: Bash(.claude/skills/pre-pr-check/run_checks.sh *), Bash(.claude/skills/pre-pr-check/run_checks.sh)
---

# Pre-PR check

```bash
.claude/skills/pre-pr-check/run_checks.sh $ARGUMENTS
```

The script prints one `PASS`/`FAIL`/`SKIP` line per check and, for failures only, a trimmed excerpt plus a path to the full log. Don't re-run the underlying tools to "see more" unless the excerpt is insufficient; read the logged file instead.

| Flag | Effect |
|---|---|
| *(none)* | all backend + frontend checks; lint scoped to files changed vs `dev-layer` |
| `--wip` | lint scoped to uncommitted/untracked files only (fast inner loop) |
| `--backend` / `--frontend` | one side only |
| `--build` | adds `npm run build` (tsc + vite production build); do this once before opening the PR |
| `--all-lint` | lint the whole tree (will fail: see below) |

## Important: the lint baseline is not clean

`CONTRIBUTING.md` says all checks must pass, but the repo still has a small lint backlog (12 `ruff` complexity findings `PLR0911/0912/0915` in 8 large functions, listed by `ruff check .`; ~36 `eslint` findings, mostly `no-explicit-any`). `pytest`, `tsc` and `vitest` are green. So:

- Lint is scoped to changed files by default. Fix **findings in lines you wrote**; don't mass-reformat files you merely touched. If a changed file has pre-existing findings you did not cause, say so in the summary instead of fixing the world.
- New code should be clean: modern typing (`list[str]`, `X | None`), ≤100 columns, no `any`.
- Prefer root-cause fixes. A suppression (`# noqa`, `eslint-disable`) needs a comment explaining why it is unavoidable.

## Reporting back

Report in this form and nothing more:

```
Checks: pytest PASS · ruff PASS · tsc PASS · vitest PASS · eslint FAIL (2)
Failures: <file:line rule: one-line cause> …
Pre-existing (not mine): <count/where, if any>
Next: <fix applied / needs decision>
```

If something fails, fix the cause, then re-run only the failing side (`--backend` or `--frontend`), not everything.

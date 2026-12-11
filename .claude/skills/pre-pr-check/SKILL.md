---
name: pre-pr-check
description: Run the repo's pre-PR quality gate (pytest, ruff, tsc, vitest, eslint, optional build) with terse output and report only what failed. Use before committing/opening a PR, or when asked "is this ready?" / "run the checks".
argument-hint: "[--wip] [--backend] [--frontend] [--build] [--all-lint] [--no-types]"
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
| `--no-types` | skip the pylint + pyright pass (it needs Node/npx for pyright; first run downloads it) |
| `--build` | adds `npm run build` (tsc + vite production build); do this once before opening the PR |
| `--all-lint` | lint the whole tree (will fail: see below) |

## What the checks cover

| Check | Scope | Why it exists |
|---|---|---|
| `pytest` | whole suite (~2s) | behaviour |
| `ruff` | changed files | style, imports, Python 3.11 syntax (CI/Docker run 3.11) and the complexity limits in `pyproject.toml` |
| `pylint+pyright (changed lines)` | only lines you added or changed (`lint_changed.py`) | what the team's editors flag and ruff/pytest miss: missing docstrings, unused args, protected access, `Optional` misuse, protocol mismatches. Pylint is limited to C/W/E/F messages; pyright to errors |
| `tsc`, `vitest` | whole frontend | types and behaviour |
| `eslint` | changed frontend files | style, `no-explicit-any` |

The pylint/pyright pass is line-scoped on purpose: untouched code has a backlog, and gating on whole files would hide new problems in noise.

## Important: the lint baseline is not clean

`CONTRIBUTING.md` says all checks must pass. Today `pytest`, `ruff`, `tsc` and `vitest` are green repo-wide; the remaining backlog is ~36 `eslint` findings (mostly `no-explicit-any`) plus older pylint/pyright findings in untouched code. So:

- Lint is scoped to changed files by default. Fix **findings in lines you wrote**; don't mass-reformat files you merely touched. If a changed file has pre-existing findings you did not cause, say so in the summary instead of fixing the world.
- New code should be clean: modern typing (`list[str]`, `X | None`), ≤100 columns, no `any`.
- Prefer root-cause fixes. A suppression (`# noqa`, `eslint-disable`) needs a comment explaining why it is unavoidable.

If ruff reports PLR0911/PLR0912/PLR0915, use `/refactor-safely` rather than suppressing.

## Reporting back

Report in this form and nothing more:

```
Checks: pytest PASS · ruff PASS · tsc PASS · vitest PASS · eslint FAIL (2)
Failures: <file:line rule: one-line cause> …
Pre-existing (not mine): <count/where, if any>
Next: <fix applied / needs decision>
```

If something fails, fix the cause, then re-run only the failing side (`--backend` or `--frontend`), not everything.

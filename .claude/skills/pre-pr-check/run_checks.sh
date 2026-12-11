#!/usr/bin/env bash
# Pre-PR checks for InterLock with terse output (a pass is one line; a failure
# prints only the tail of that check's log), so Claude doesn't spend tokens
# reading thousands of lines of green test output.
#
# Usage: run_checks.sh [--backend] [--frontend] [--build] [--all-lint] [--wip] [--no-types]
#   (no flags)  run backend + frontend checks
#   --build     also run the production frontend build (slower)
#   --no-types  skip the pylint/pyright pass on changed lines (it needs node/npx for pyright)
#   --wip       scope lint to uncommitted/untracked files only (fast inner loop)
#   --all-lint  lint the whole tree instead of only changed files (the repo has
#               a large pre-existing lint backlog, so the default is changed files)
#
# Exit code is non-zero if any check fails. Needs python venv at .venv.

set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT" || exit 2

DO_BACK=1; DO_FRONT=1; DO_BUILD=0; ALL_LINT=0; WIP=0; TYPES=1
if [ $# -gt 0 ]; then
  DO_BACK=0; DO_FRONT=0
  for a in "$@"; do
    case "$a" in
      --wip) WIP=1 ;;
      --no-types) TYPES=0 ;;
      --backend) DO_BACK=1 ;;
      --frontend) DO_FRONT=1 ;;
      --build) DO_BUILD=1; DO_FRONT=1 ;;
      --all-lint) ALL_LINT=1; DO_BACK=1; DO_FRONT=1 ;;
      *) echo "unknown flag: $a" >&2; exit 2 ;;
    esac
  done
  # --wip alone means "everything, scoped to working-tree changes"
  # --wip / --no-types alone mean "everything"
  if [ "$DO_BACK" = 0 ] && [ "$DO_FRONT" = 0 ]; then DO_BACK=1; DO_FRONT=1; fi
fi

[ -f .venv/bin/activate ] && . .venv/bin/activate

# Base branch for "changed files": dev-layer (the PR target), else main.
BASE=""
for cand in origin/dev-layer dev-layer origin/main main; do
  if git rev-parse --verify -q "$cand" >/dev/null; then BASE="$cand"; break; fi
done

changed() { # list changed+untracked files matching a grep -E pattern
  { [ "$WIP" = 1 ] || git diff --name-only --diff-filter=ACMR "${BASE:-HEAD}"...HEAD 2>/dev/null
    git diff --name-only --diff-filter=ACMR HEAD 2>/dev/null
    git ls-files --others --exclude-standard; } | sort -u | grep -E "$1" || true
}

LOGDIR="$(mktemp -d)"
FAILED=0

run() { # run <label> <cmd...>; prints one line, tail of log on failure
  local label="$1"; shift
  local log="$LOGDIR/$(echo "$label" | tr ' /' '__').log"
  local start=$SECONDS
  if "$@" >"$log" 2>&1; then
    printf 'PASS  %-28s (%ss)\n' "$label" "$((SECONDS - start))"
  else
    FAILED=1
    printf 'FAIL  %-28s (%ss)\n' "$label" "$((SECONDS - start))"
    if [ "$(wc -l <"$log")" -gt 24 ]; then
      { head -n 14 "$log"; echo "      ... ($(wc -l <"$log") lines; full log: $log)"; tail -n 4 "$log"; } | sed 's/^/      /'
    else
      sed 's/^/      /' "$log"
    fi
  fi
}

skip() { printf 'SKIP  %-28s %s\n' "$1" "$2"; }

if [ "$DO_BACK" = 1 ]; then
  run "pytest" pytest -q -x --tb=short
  if [ "$ALL_LINT" = 1 ]; then
    run "ruff (all)" ruff check --output-format concise .
  else
    PYFILES="$(changed '\.py$')"
    if [ -n "$PYFILES" ]; then
      # shellcheck disable=SC2086
      run "ruff (changed: $(echo "$PYFILES" | wc -l | tr -d ' '))" ruff check --output-format concise $PYFILES
    else
      skip "ruff" "no changed .py files"
    fi
  fi
fi

if [ "$DO_BACK" = 1 ] && [ "$TYPES" = 1 ]; then
  WIPFLAG=""; [ "$WIP" = 1 ] && WIPFLAG="--wip"
  run "pylint+pyright (changed lines)" python3 "$ROOT/.claude/skills/pre-pr-check/lint_changed.py" $WIPFLAG
fi

if [ "$DO_FRONT" = 1 ]; then
  cd "$ROOT/frontend" || exit 2
  run "tsc --noEmit" npx tsc --noEmit
  run "vitest" npx vitest run
  if [ "$ALL_LINT" = 1 ]; then
    run "eslint (all)" npm run lint
  else
    cd "$ROOT" || exit 2
    TSFILES="$(changed '^frontend/.*\.(ts|tsx)$' | sed 's|^frontend/||')"
    cd "$ROOT/frontend" || exit 2
    if [ -n "$TSFILES" ]; then
      # shellcheck disable=SC2086
      run "eslint (changed: $(echo "$TSFILES" | wc -l | tr -d ' '))" \
        npx eslint $TSFILES --format unix --ext ts,tsx --report-unused-disable-directives --max-warnings 0
    else
      skip "eslint" "no changed frontend files"
    fi
  fi
  [ "$DO_BUILD" = 1 ] && run "npm run build" npm run build
  cd "$ROOT" || exit 2
fi

echo "---"
if [ "$FAILED" = 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED (logs: $LOGDIR)"; fi
exit "$FAILED"

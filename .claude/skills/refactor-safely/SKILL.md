---
name: refactor-safely
description: Refactor existing code without changing behaviour, backed by characterization tests and verified against the original source. Use when asked to refactor, split, simplify or clean up a function or module, when ruff reports PLR0911/PLR0912/PLR0915 (too many returns, branches or statements), or when a function is too big to change safely. Use it even for a small refactor if the code has little test coverage.
argument-hint: "<file>[:<line>] or <function name>"
---

# Refactor safely

Input: `$ARGUMENTS`. Goal: same behaviour, simpler structure, with proof. Most code in this repo has thin tests, so "the tests still pass" proves little until you have written some.

## 1. Measure, don't read the whole file

```bash
source .venv/bin/activate
ruff check <file> --select PLR0911,PLR0912,PLR0915 --output-format concise   # which function, how bad
sed -n '<start>,<end>p' <file>                                                # read only that function
```

Limits (`pyproject.toml`): 20 branches, 80 statements, 8 returns. Fix the code; don't raise the limits.

## 2. Pin current behaviour first

Find existing coverage: `grep -rn "<method or class>" tests/`. For every return path, error string, side effect order and (for SQL-building code) every executed statement that is not already asserted, write a **characterization test** that pins what the code does today, even if it looks odd. Use fakes that record calls; no network. Follow `/write-tests` for placement and house style (docstrings, `Any`-typed partial fakes, reasoned pylint disables).

Run them against the **unrefactored** code and confirm they pass. A test that was only ever run against the refactored code proves nothing.

## 3. Refactor in small, behaviour-neutral moves

- Guard clauses and merged equivalent early returns; keep the order of checks (the first failing check is the one reported).
- Extract cohesive private helpers (`_name`, one-line docstring) per step; a helper that doesn't use `self` is a `@staticmethod`.
- **Pass narrowed values into helpers** (e.g. `database_name: str` after you checked it) instead of the whole DTO or `self.executor`. Re-reading an `Optional` inside the helper loses pyright's narrowing and shows up as new editor errors.
- Keep public signatures, return values, messages, log/audit calls and exceptions identical. No behaviour fixes mixed in: note them and do them separately.
- On Python 3.11 (CI/Docker): no line breaks inside `{}` of single-quoted f-strings.

## 4. Verify (all of these, they catch different things)

```bash
pytest -q                                              # suite + new tests
ruff check <touched files>                             # complexity gone, no new findings
.claude/skills/pre-pr-check/run_checks.sh --wip --backend   # adds pylint + pyright on changed lines
```

Then prove the new tests describe the *original*:

```bash
S=$(mktemp -d) && git archive HEAD | tar -x -C "$S"
cp <new/changed test files> "$S/<same relative paths>"
(cd "$S" && PYTHONPATH="$S" python -m pytest -q <those test files>)   # must pass on pre-refactor code
```

## Parallelising a large clean-up

Independent files can be refactored by parallel subagents. Give each: the file and function with the measured finding, the limits above, "behaviour-preserving, characterization tests first, no edits outside your files, no pyproject changes, no git state changes", and ask for before/after metrics and the tests added. Afterwards run the whole verification above yourself rather than trusting the reports; subagents have missed pyright and pylint issues that only showed up in the editor.

## Report

Per function: before/after metric, helpers extracted, tests added and what they pin, anything uncertain (e.g. an unreachable branch you could not test).

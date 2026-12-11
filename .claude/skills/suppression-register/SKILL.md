---
name: suppression-register
description: Record every lint and type-check suppression in the repo (noqa, type ignore, pylint disable, pyright, ts-ignore, eslint-disable, plus ruff/pylint/pyright config ignores) in one reviewable file with the reason for each. Use when asked to audit, list or review suppressions, before adding or removing any suppression, when a lint rule seems "too noisy" and someone proposes silencing it, or before a PR that touches pyproject.toml lint config.
argument-hint: "[check|write]"
---

# Suppression register

Input: `$ARGUMENTS` (default `write`). Goal: every place the repo silences a checker is listed in `docs/SUPPRESSIONS.md` with a reason, so suppressions are visible in review and cannot accumulate unnoticed.

A suppression is a decision to live with a known problem. The register exists so that decision is explicit, justified and reviewed, not so suppressing becomes easy.

## Commands

```bash
python .claude/skills/suppression-register/scan_suppressions.py            # regenerate docs/SUPPRESSIONS.md
python .claude/skills/suppression-register/scan_suppressions.py --check    # exit 1 if the register is stale
python .claude/skills/suppression-register/scan_suppressions.py --print    # show without writing
```

It scans `src`, `tests`, `scripts`, `development`, `frontend/src` and the root deploy script for inline markers, and reads `pyproject.toml` (ruff `ignore` / `per-file-ignores`, pylint `disable`) and `pyrightconfig.json` for central ones. `--check` ignores line numbers, so unrelated edits do not make it stale; adding, removing or re-wording a suppression does.

## When you are about to suppress something

1. **Try to fix it first.** Most of this repo's past suppressions hid real problems: unnarrowed Optionals, unused fake parameters, dead dependencies, `getattr` with a constant. Fix the cause where you can; the usual fixes are in `/repo-map` (Gotchas) and `/write-tests`.
2. **Prefer central config over inline** for a rule that is wrong for a whole area (for example ruff `per-file-ignores` for `tests/**`). One reasoned entry in `pyproject.toml` beats the same comment in twenty files.
3. **If it must be inline, give the reason on the same line or the comment directly above.** The scanner reads both. A reason says why fixing is wrong here (for example "circular import: the user domain imports the sod contracts"), not that it is inconvenient.
4. **Be specific.** `# pylint: disable=protected-access` not a blanket disable; `# noqa: PLC0415` not a bare `# noqa`; never `# type: ignore` (use a typed `Any` helper or fix the type; the house style is in `/write-tests`).
5. **Regenerate the register** and include `docs/SUPPRESSIONS.md` in the same change.

## Reviewing or auditing

1. Run the scanner, then open `docs/SUPPRESSIONS.md`. The header shows the total and how many entries have no stated reason; the "Missing a reason" section lists them.
2. For each entry decide: fix it, justify it, or move it to central config. Re-test the suppression by removing it temporarily and running the relevant checker; if nothing complains it is dead and should go (a rule family that is not enabled makes a `noqa` for it a no-op).
3. Report: totals before/after, entries removed, entries still lacking a reason.

## Keeping it honest

- Run `--check` in `/pre-pr-check`-style flows or CI so a new suppression without a register update is noticed.
- Never edit `docs/SUPPRESSIONS.md` by hand; it is regenerated from the code.
- Do not satisfy the register by weakening the scanner or by deleting a reason; a missing reason is the signal the register is meant to give.

---
name: update-docs
description: Update the in-repo documentation affected by a code change (feature completion tracker, feature spec pages, architecture, getting-started, deployment docs) with minimal reading. Use after finishing a feature, behaviour change, new endpoint/page, new env var, or deployment change.
argument-hint: "[what changed, or leave blank to use the git diff]"
---

# Update docs for a change

Change: `$ARGUMENTS` (if blank, derive from `git diff --stat dev-layer...HEAD` and `git status --short`; read only filenames, not the full diff, unless needed).

## Decide which docs are affected (don't open the rest)

| If the change… | Update | Notes |
|---|---|---|
| adds/changes a user-visible feature, tab, or button | `docs/features/FEATURE_COMPLETION.md`: the table row(s) for that Page/Tab/Feature | set `Implemented` (Full/Partial/Placeholder/None) and `Test` (Y only if a test asserts the behaviour); leave `Pass`/`QA Sign Off` blank (manual); bump "Last Updated" |
| changes what a page/tab does or its API contract | the matching spec: `docs/features/pages/<PAGE>.md` and/or `docs/features/tabs/<Page>/<TAB>.md` | find with `ls docs/features/tabs/<Page>`; edit the affected section only |
| changes layering, wiring, persistence, or runtime model | `docs/ARCHITECTURE.md` | sections: Current Architecture, Current Runtime Model, Strengths/Limitations; repo structure list at the bottom |
| adds a setup step, env var, or command | `README.md` (Quick Start / Environment Variables / Testing) and `docs/getting-started/QUICKSTART.md` or `LOCAL_SETUP.md` | |
| touches provider code/ports | `docs/getting-started/ADDING_A_DATABASE_PROVIDER.md` | the "five seams" table |
| touches deploy/CI/service spec | `docs/deployment/*` (see `/deploy-and-environments`) | |
| adds a new doc file | link it from `docs/README.md` (and `docs/features/INDEX.md` for feature pages) | |

## Rules

- Tracked docs here are engineering docs. Business/sales/roadmap material lives in the gitignored local `Documentation/` folder: never copy it in, never reference its contents.
- `docs/features/**` is AI-generated reference written Snowflake-first; edit only the parts the change touches, and keep Snowflake terms where they already exist. Don't rewrite or "clean up" whole pages.
- Don't claim a capability that code doesn't implement. If a feature is a placeholder/stub (e.g. health-check scanners returning `implemented: false`), the doc must say so.
- Use the same terminology as the code (route paths, DTO field names). Link to source with relative paths rather than pasting code.
- Keep edits small: a changed sentence/table row beats a rewritten section.

## Finish

List the doc files changed with one line each; if none needed updating, say why in one line.

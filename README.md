# GovSphere Prototype Foundation

GovSphere is a Streamlit-based Snowflake governance workspace for RBAC, RLS, segregation-of-duties, and drift management. This repository is now structured as an early prototype foundation that preserves the useful naming conventions and control concepts from the archived client RBAC model while simplifying the operating model for a cleaner rebuild.

## Current focus

This first implementation slice is intentionally narrow:

- establish a runnable Streamlit app scaffold
- define a simplified Snowflake control layer and bootstrap sequence
- document how the archived RBAC model informs the new design
- provide clear next implementation targets for RBAC, RLS, SoD, drift, and migration

Full automation logic is not implemented yet. The current code proves application structure, bootstrap boundaries, and documentation direction.

## Documentation map

- [Documentation/IDEA.md](Documentation/IDEA.md): product vision and scope
- [Documentation/ARCHITECTURE.md](Documentation/ARCHITECTURE.md): target architecture and repository layout
- [Documentation/SETUP.md](Documentation/SETUP.md): local development and Snowflake runtime assumptions
- [Documentation/LEGACY_RBAC_FOUNDATION.md](Documentation/LEGACY_RBAC_FOUNDATION.md): archived RBAC model, naming conventions, and simplification decisions
- [Documentation/GOVERNANCE_PROJECT_PLAN.md](Documentation/GOVERNANCE_PROJECT_PLAN.md): implementation roadmap for the next delivery slices
- [Documentation/PROMPT.md](Documentation/PROMPT.md): preserved historical prompt material

## Repository layout

```text
.
|-- config.py
|-- requirements.txt
|-- streamlit_app.py
|-- pages/
|-- utils/
`-- Documentation/
```

## Quick start

1. Create a Python environment and install dependencies with `pip install -r requirements.txt`.
2. Run `streamlit run streamlit_app.py` for local development.
3. Connect the app to Snowflake when you are ready to validate bootstrapping and live control-table behavior.

The app is designed to degrade cleanly when a Snowpark session is not available so documentation and page shells can still be reviewed locally.

## Archived model carried forward

The new foundation deliberately preserves:

- trust-prefixed account role naming such as `GSTT__ENGINEER`
- a consistent access-level vocabulary such as `OWNER`, `WRITER`, `READER`, and `METADATA`
- diff-based reconciliation as the preferred long-term operating model

The new foundation deliberately avoids:

- hidden role suppression side effects for bespoke access
- manual multi-step control-table choreography as the default workflow
- deprecated full redeploy task patterns from the archive

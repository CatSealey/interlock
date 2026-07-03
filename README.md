# InterLock: Snowflake Governance Prototype

InterLock is a Streamlit-based governance prototype for Snowflake. It brings RBAC, row-level security, segregation-of-duties analysis, monitoring, migration planning, and governance documentation into one operator-facing workspace.

The current repository is best understood as a product prototype and documentation pack, not a finished SaaS platform. The app is usable for demos, design validation, and workflow exploration. Production-grade persistence, deployment, and multi-tenant isolation remain roadmap items.

## Current State

- 13 Streamlit pages covering governance, monitoring, migration, and documentation workflows
- Session-state-backed repositories and services wired through a dependency-injection container
- Mock-friendly operation for UI and workflow testing without a live Snowflake connection
- Detailed blueprint, pricing, and pitch materials under [Documentation/Blueprints](Documentation/Blueprints)
- Legacy implementation reference docs under [Documentation/Features](Documentation/Features)

## What InterLock Is Today

- A prototype control-plane experience for Snowflake governance teams
- A coherent demo and design surface for RBAC, RLS, SoD, health checks, integrations, and templates
- A modular Python codebase with domain, application, infrastructure, and UI layers

## What InterLock Is Not Yet

- Not yet a multi-tenant SaaS product
- Not yet backed by a dedicated Postgres or Snowflake control-plane database in this repository
- Not yet shipping a production FastAPI service layer
- Not yet a complete automated remediation engine for customer production environments

## Product Naming Note

Some older documentation in this repository still uses the name `GovSphere`. That was an earlier internal codename for the same concept. The current product name for pitch and planning purposes is `InterLock`.

## Repository Layout

```text
.
├── interlock.py
├── config.py
├── requirements.txt
├── pages/
│   ├── 0_Testing_Dashboard.py
│   ├── 1_RBAC_Orchestration.py
│   ├── 2_RLS_Planner.py
│   ├── 3_SoD_Workspace.py
│   ├── 4_Health_Checks.py
│   ├── 5_User_Management.py
│   ├── 6_Auth_Network_Security.py
│   ├── 7_Monitoring.py
│   ├── 8_Integrations.py
│   ├── 9_Data_Governance.py
│   ├── 10_Migration_Studio.py
│   ├── 11_Governance_Templates.py
│   └── 12_Knowledge_Base.py
├── src/
│   ├── application/
│   ├── domain/
│   ├── infrastructure/
│   ├── ui/
│   └── utils/
├── tests/
└── Documentation/
```

## Quick Start

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the app

```bash
export MOCK_SNOWFLAKE=true
streamlit run interlock.py
```

Open `http://localhost:8501`.

## Testing

- UI and workflow testing: use the Testing Dashboard and mock mode
- Automated tests: `pytest tests/`
- Current persistence model: Streamlit session state via repository adapters

See [Documentation/TESTING_GUIDE.md](Documentation/TESTING_GUIDE.md) and [Documentation/TESTING_WITHOUT_SNOWFLAKE.md](Documentation/TESTING_WITHOUT_SNOWFLAKE.md).

## Documentation Map

### Source-of-truth pitch and planning docs

- [Documentation/IDEA.md](Documentation/IDEA.md) - product vision and framing
- [Documentation/Blueprints/Project-Blueprint.md](Documentation/Blueprints/Project-Blueprint.md) - scope, architecture direction, and work breakdown
- [Documentation/Blueprints/Project-Plan.md](Documentation/Blueprints/Project-Plan.md) - time, cost, pricing, and ROI model
- [Documentation/Blueprints/Marketing-Sales-Potential.md](Documentation/Blueprints/Marketing-Sales-Potential.md) - positioning, buyers, commercial model, and GTM
- [Documentation/Blueprints/Technical-Functional-Specification.md](Documentation/Blueprints/Technical-Functional-Specification.md) - current functional and technical specification
- [Documentation/Blueprints/Next-Steps-Checklist.md](Documentation/Blueprints/Next-Steps-Checklist.md) - pilot and launch readiness checklist

### Technical orientation

- [Documentation/ARCHITECTURE.md](Documentation/ARCHITECTURE.md) - current repo architecture and target evolution
- [Documentation/SETUP.md](Documentation/SETUP.md) - local setup
- [Documentation/TESTING_GUIDE.md](Documentation/TESTING_GUIDE.md) - current testing model

### Reference implementation docs

- [Documentation/Features/INDEX.md](Documentation/Features/INDEX.md) - detailed feature reference

The `Documentation/Features` folder is useful reference material, but much of it was generated earlier under the `GovSphere` codename and should not be treated as the primary source for current product maturity, deployment readiness, or commercial claims.

## Limitations and Roadmap

- Current persistence is session-state backed, not production-grade operational storage
- Live Snowflake execution is not the primary tested path in this repository today
- Production deployment, CI/CD hardening, multi-tenant isolation, and commercial packaging are still roadmap work

## Development Commands

```bash
streamlit run interlock.py
pytest tests/
```

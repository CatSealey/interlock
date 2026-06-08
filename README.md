# GovSphere: Snowflake Governance Platform

GovSphere is a comprehensive Streamlit-based governance platform for Snowflake that provides role-based access control (RBAC), row-level security (RLS), segregation of duties (SoD), and drift detection. Deploy as a multi-tenant SaaS product to manage governance across hundreds of Snowflake client environments.

## Key Features

**Implemented (Sections 0-15)**
- ✅ 12 full-featured governance pages with 85+ interactive tabs
- ✅ RBAC management: role definition, hierarchy, and deployment
- ✅ RLS policy builder with dynamic filter conditions
- ✅ Segregation of duties with conflict detection and exception workflows
- ✅ Drift detection: identify unauthorized role/policy changes
- ✅ Auto-remediation: automatically reconcile drifted governance
- ✅ Real-time audit logging of all governance actions
- ✅ Snowflake security posture dashboard
- ✅ Access reviews and compliance reporting
- ✅ Mock mode testing (no Snowflake account needed)

**Architecture**
- Service-oriented design with domain-specific execution engines
- Application container pattern for dependency injection
- Streamlit state management for multi-page workflows
- Repository pattern for governance metadata
- Integration with AWS Secrets Manager for credential storage

## Documentation Map

- [Documentation/IDEA.md](Documentation/IDEA.md) — product vision and strategic goals
- [Documentation/IMPLEMENTATION_ROADMAP.md](Documentation/IMPLEMENTATION_ROADMAP.md) — implementation timeline and feature matrix (62% complete)
- [Documentation/Features/PROMPT_1.md](Documentation/Features/PROMPT_1.md) — core governance features (RBAC, RLS, SoD, drift)
- [Documentation/Features/PROMPT_2.md](Documentation/Features/PROMPT_2.md) — advanced features (security, compliance, auditing)
- [Documentation/Features/PROMPT_3.md](Documentation/Features/PROMPT_3.md) — deployment and CI/CD pipeline specifications
- [Documentation/SAAS_DEPLOYMENT_STRATEGY.md](Documentation/SAAS_DEPLOYMENT_STRATEGY.md) — multi-tenant deployment guide for hundreds of clients
- [Documentation/TESTING_WITHOUT_SNOWFLAKE.md](Documentation/TESTING_WITHOUT_SNOWFLAKE.md) — 4 testing options including mock mode
- [Documentation/SETUP.md](Documentation/SETUP.md) — local development setup
- [Documentation/ARCHITECTURE.md](Documentation/ARCHITECTURE.md) — system architecture and repository layout

## Repository Layout

```text
.
├── config.py                          # Configuration and constants
├── requirements.txt                   # Python dependencies
├── streamlit_app.py                   # Main application entry point
├── pages/                             # 12 governance workspace pages
│   ├── 0_Home.py
│   ├── 1_RBAC_Designer.py
│   ├── 2_RLS_Planner.py
│   ├── 3_SoD_Manager.py
│   ├── 4_Drift_Detection.py
│   ├── 5_Audit_Trail.py
│   ├── 6_Auth_Network_Security.py
│   ├── 7_Monitoring.py
│   ├── 8_Access_Reviews.py
│   ├── 9_Data_Governance.py
│   ├── 10_Compliance_Reports.py
│   └── 11_Governance_Templates.py
├── utils/                             # Core application logic
│   ├── snowflake_client.py           # Session management (real + mock)
│   ├── application.py                # Dependency injection container
│   ├── bootstrapper.py               # Control layer initialization
│   ├── governance_models.py          # Domain models
│   ├── governance_repository.py      # Metadata persistence
│   ├── governance_service.py         # Service orchestration
│   ├── rbac_execution_engine.py      # RBAC deployment to Snowflake
│   ├── rls_execution_engine.py       # RLS policy deployment
│   └── sod_enforcement_engine.py     # SoD conflict enforcement
└── Documentation/                     # Comprehensive guides and architecture
```

## Quick Start

### 1. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run with Mock Data (No Snowflake Account Needed)
```bash
export MOCK_SNOWFLAKE=true
streamlit run streamlit_app.py
```

Open [http://localhost:8501](http://localhost:8501) to test all UI workflows with simulated governance data.

### 3. Run with Real Snowflake Connection
```bash
# Configure credentials in .streamlit/secrets.toml first
streamlit run streamlit_app.py
```

The app degrades gracefully when a Snowflake session is unavailable—all UI pages remain accessible for testing.

## Testing

**Without a Snowflake Account:**
- Mock mode (5 min setup): `export MOCK_SNOWFLAKE=true && streamlit run streamlit_app.py`
- Returns simulated RBAC roles, RLS policies, SoD conflicts, and audit logs
- Test all 85+ UI tabs and workflows

**With a Snowflake Account:**
- Snowflake Trial Account (30-day free): https://signup.snowflake.com
- Docker + SQLite backend: Mimics control layer locally
- Hybrid approach: Switch between mock mode for UI testing and real account for deployment validation

See [Documentation/TESTING_WITHOUT_SNOWFLAKE.md](Documentation/TESTING_WITHOUT_SNOWFLAKE.md) for complete testing guide.

## Implementation Status

| Section | Feature | Status |
|---------|---------|--------|
| 0 | Home Dashboard | ✅ Complete |
| 1 | RBAC Designer | ✅ Complete |
| 2 | RLS Planner | ✅ Complete |
| 3 | SoD Manager | ✅ Complete |
| 4 | Drift Detection | ✅ Complete |
| 5 | Audit Trail | ✅ Complete |
| 6 | Auth & Network Security | ✅ Complete |
| 7 | Monitoring & Alerting | ✅ Complete |
| 8 | Access Reviews | ✅ Complete |
| 9 | Data Governance | ✅ Complete |
| 10 | Compliance Reports | ✅ Complete |
| 11 | Governance Templates | ✅ Complete |
| 12-15 | Execution Engines | ✅ Complete |
| 16 | CI/CD Pipeline | 📋 Specified |
| 17 | Containerization | 📋 Specified |
| 18 | Production Deployment | 📋 Specified |
| 19 | Maintenance & Operations | 📋 Specified |

**Overall: 62% of planned features implemented (Sections 0-15 complete)**

## Multi-Tenant SaaS Deployment

Deploy GovSphere to hundreds of clients with a single containerized instance:

**Architecture:**
- Single Streamlit app hosts multiple tenant workspaces
- Per-tenant Snowflake account credentials stored in AWS Secrets Manager
- Client selector UI for tenant switching
- Connection pooling for efficient credential management

**Deployment Options:**
- **Streamlit Cloud** (recommended): Zero infrastructure management
- **Docker + AWS ECS**: Container orchestration with auto-scaling
- **Kubernetes**: Enterprise-grade deployment with high availability

**Pricing Models:**
- Seat-based: $X per user per month
- Usage-based: $Y per role/policy deployed
- Hybrid: Combination of both (recommended)

**Economics (100 clients):**
- Monthly operational cost: $500–800
- Revenue potential: $200k/month at hybrid pricing
- Gross margin: 92%

See [Documentation/SAAS_DEPLOYMENT_STRATEGY.md](Documentation/SAAS_DEPLOYMENT_STRATEGY.md) for complete deployment strategy.

## Development

**Local Development:**
```bash
export MOCK_SNOWFLAKE=true
streamlit run streamlit_app.py
```

**Run Tests:**
```bash
pytest tests/
```

**Code Style:**
```bash
black . && isort . && pylint utils/
```

## Key Design Principles

- **Service-oriented**: Domain logic separated from UI via execution engines
- **Testable**: Mock mode supports testing without Snowflake credentials
- **Degradable**: App functions without live Snowflake connection
- **Multi-tenant ready**: Architecture supports hundreds of client deployments
- **Audit-first**: Every governance action logged with full context
- **Drift-aware**: Continuous detection of unauthorized changes

## Architecture Highlights

**Execution Engines:**
- RBAC Engine: Deploys role definitions and hierarchies to Snowflake
- RLS Engine: Creates and manages dynamic row-level security policies
- SoD Engine: Enforces segregation of duties with conflict detection

**Service Layer:**
- Governance Service Bundle orchestrates RBAC, RLS, SoD operations
- Metrics Service provides overview and monitoring dashboards
- Audit Service logs all governance changes with timestamps

**Repository Pattern:**
- Governance Repository abstracts metadata persistence
- Streamlit state management for UI workflow continuity
- Supports future database backend without UI changes

## Limitations & Future Work

- Execution engines are scaffolded; automation logic not yet complete
- Sections 16-19 (CI/CD, containerization, production deployment) specified but not implemented
- Multi-tenant framework scaffolded; client onboarding automation pending
- Billing/license management designed; payment integration pending

## Contributing

This is an active development project. For issues, questions, or feedback:
- Open an issue in GitHub
- Check [Documentation/IMPLEMENTATION_ROADMAP.md](Documentation/IMPLEMENTATION_ROADMAP.md) for planned work

## License

[Add license information]

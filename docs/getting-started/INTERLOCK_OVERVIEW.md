# InterLock: Snowflake RBAC & Governance Tool

## Quick Overview

**InterLock** is a comprehensive Snowflake governance platform designed to simplify access control, security policy management, and compliance workflows. It brings together role-based access control (RBAC), row-level security (RLS), data governance, and operational monitoring—all in one intuitive interface.

Think of it as a command center for Snowflake security: you can provision users, manage roles, plan security policies, track compliance, and detect anomalies—all without writing raw SQL.

---

## Core Capabilities at a Glance

### 🔐 Access Governance
- **RBAC Orchestration**: Create, update, and manage role hierarchies with visual hierarchy explorer
- **User Management**: Provision/offboard users (standard, service principals, admins, contractors)
- **Auth & Network Policies**: Define authentication requirements and IP-based access controls
- **Credentials & Tokens**: Generate and manage API keys, PATs, and service account credentials

### 🛡️ Data Protection
- **Row-Level Security (RLS) Planning**: Design and test row-level security policies
- **Segregation of Duties (SoD)**: Model and detect conflicts between roles
- **Policy Exception Management**: Handle break-glass scenarios with time-bound approvals
- **Data Governance**: Asset cataloging, lineage tracking, and sensitivity assessment

### 🏥 Operations & Visibility
- **Health Checks**: Monitor inactive users, dormant roles, privilege footprint, future grants
- **RBAC Drift Detection**: Spot discrepancies between intended and actual role assignments
- **Audit Trail**: Comprehensive logging of all privileged actions
- **Monitoring Dashboard**: Real-time insights into system health and compliance posture

### 🔄 Change Management
- **Migration Studio**: Plan and execute Snowflake governance migrations from legacy systems
- **Governance Templates**: Industry-specific role templates (Finance, Healthcare, Public Sector, etc.)
- **Compliance Documentation**: Auto-generate governance artifacts for audit reviews
- **Change Request Workflow**: Track approvals and execution of governance changes

### 🔌 Integrations
- **Notifications**: Slack, Teams, Email alerts
- **Data Tools**: dbt, Tableau, Looker, Matillion job triggers
- **Identity Providers**: Azure AD, Okta, SAML, SCIM
- **Webhooks**: Custom integration endpoints

---

## How It Works: Key Workflows

### Scenario 1: Provisioning a New User
1. Go to **User Management** → **User Provisioning**
2. Select user type (Standard, Service Principal, Admin, Contractor)
3. Fill in user details (email, department, start date, etc.)
4. System validates the request and stores it
5. Audit trail captures the action automatically

### Scenario 2: Planning a Role Hierarchy
1. Go to **RBAC** → **Hierarchy Explorer**
2. View your current role structure visually
3. Identify gaps or conflicts with SoD analyzer
4. Refine roles using drag-and-drop tools
5. Export plan for review

### Scenario 3: Detecting Security Issues
1. Go to **Health Checks** → Run automated scans
2. System checks for:
   - Inactive users (90+ days)
   - Dormant roles (180+ days)
   - ACCOUNTADMIN role misuse
   - Overly permissive grants
3. View findings and recommended remediations
4. Approve and execute fixes with one click

### Scenario 4: Handling Exceptions
1. Go to **RBAC** → **SoD Workspace**
2. Document business justification for a temporary exception
3. Set automatic expiration date (default: 30 days)
4. Submit for dual-signer approval
5. System monitors and auto-revokes on expiration

---

## Architecture Overview

```
┌───────────────────────────────┐      ┌───────────────────────────────┐
│  Streamlit Web Application    │      │  React + TypeScript Frontend  │
│  (interlock.py + pages/)      │      │  (frontend/, via FastAPI)     │
└────────┬───────────────────────┘      └────────────┬──────────────────┘
         │                                            │
         ▼                                            ▼
┌─────────────────┐                          ┌────────────────────┐
│  Application    │                          │  FastAPI app        │
│  Layer          │                          │  (src/api/)          │
│  (Use Cases,    │                          └────────────────────┘
│  Dependency     │
│  Injection)     │
└─────────────────┘
    │
    ▼
┌────────────────────────────────────────────────────────┐
│  Domain Layer (Business Logic)                         │
│  ├─ RBAC Services                                      │
│  ├─ RLS Planning Services                              │
│  ├─ Data Governance Services                           │
│  ├─ Health Check Validators                            │
│  ├─ User Management Services                           │
│  └─ More...                                            │
└────────────────────────────────────────────────────────┘
    │
    ▼
┌────────────────────────────────────────────────────────┐
│  Infrastructure Layer                                  │
│  ├─ Database provider abstraction (Snowflake today)    │
│  ├─ State Store (Streamlit pages: st.session_state)    │
│  ├─ Audit Logger                                       │
│  └─ Repositories                                       │
└────────────────────────────────────────────────────────┘
```

**Design Philosophy**: Clean separation of concerns following SOLID principles and DDD (Domain-Driven Design). Both front ends share the same domain/application/infrastructure layers, which are easy to test, extend, and eventually migrate to production databases.

---

## Current Status

### ✅ What's Working Now
- Complete UI for all governance workflows
- In-memory state management for demos
- Mock data generation for testing
- Comprehensive audit logging
- Role hierarchy visualization
- Service wiring and dependency injection
- Policy templating system
- Exception management workflows

### 🚧 What's In Progress
- Snowflake connector integration
- Production database (replacing session state)
- Actual policy execution on Snowflake
- API job orchestration

### ❌ What's Not Yet Ready
- Durable multi-user persistence
- Production-grade Snowflake ingestion
- Hosted SaaS deployment
- Full role-based access to the app itself

---

## The Main Pages

| Page | Purpose | Key Features |
|------|---------|--------------|
| **Home** | Dashboard & quickstart | Setup wizard, demo modes, governance overview |
| **RBAC** | Role orchestration | Hierarchy explorer, conflict detection, template builder |
| **Data Governance** | Asset & quality management | Catalog, lineage, sensitivity scoring |
| **Health Checks** | System diagnostics | Dormancy, drift, compliance scans |
| **User Management** | Identity lifecycle | Provisioning, offboarding, auth policies |
| **Auth & Network** | Security policies | Network rules, authentication methods, compliance |
| **Monitoring** | Operations & observability | RBAC drift, task monitoring, audit trails |
| **Integrations** | External connections | Slack, Teams, identity providers, data tools |
| **Migration Studio** | Legacy conversion | Assessment, import, dry-run, execution |
| **Governance Templates** | Compliance automation | Role templates, documents, training, reviews |
| **Knowledge Base** | Documentation | Searchable library, best practices |

---

## Key Concepts

### Role Hierarchy
A role is like a permission group. Roles can inherit from other roles (parent-child relationships). The tool visualizes these relationships and helps you avoid circular dependencies and compliance conflicts.

### Segregation of Duties (SoD)
Some roles shouldn't be held by the same person (e.g., approver + executor). The tool detects these conflicts and can auto-create exceptions with expiration dates.

### Policy Exceptions
Not every rule can be absolute. The tool supports time-bound, audited exceptions—perfect for break-glass scenarios. They expire automatically unless renewed.

### Audit Trail
Every action (create, update, delete, execute) is logged with who did it, when, and why. This is crucial for compliance audits.

---

## Technology Stack

- **Frontends**: Streamlit (Python, `pages/`) and React + TypeScript (`frontend/`, the primary surface for new work)
- **Backend**: Python (FastAPI in `src/api/`, plus domain services and repositories shared by both front ends)
- **State Management**: Streamlit pages use `st.session_state`; the FastAPI/React stack talks to the repository layer directly. No durable production database yet.
- **Integration Points**: Snowflake, Slack, Teams, Azure AD, Okta, dbt, Tableau, Looker
- **Logging**: Custom audit logger with structured event capture

---

## Getting Started (for Developers)

```bash
# Clone the repo
git clone <repo-url>
cd interlock-database-governance

# Install backend dependencies
pip install -r requirements.txt

# Run the Streamlit app
streamlit run interlock.py
# Navigate to http://localhost:8501

# Or run the FastAPI + React stack (see docs/getting-started/QUICKSTART.md)
python -m src.api.main        # backend on http://localhost:8000
cd frontend && npm install && npm run dev   # frontend on http://localhost:5173
```

Key directories:
- `pages/` - Streamlit page definitions
- `frontend/src/` - React pages, components, hooks, services
- `src/api/` - FastAPI app
- `src/domain/` - Business logic (RBAC, RLS, governance services)
- `src/application/` - Use cases and dependency injection
- `src/infrastructure/` - Data persistence, database provider abstraction, and logging
- `src/presentation/` - Streamlit UI components

---

## Next Steps

1. **For Demos**: Use the built-in mock data and demo modes
2. **For Integration**: Connect to your Snowflake account via the Auth & Network page
3. **For Customization**: Sector-specific role templates are in Governance Templates
4. **For Questions**: Check the Knowledge Base tab for detailed workflows

---

## Questions?

Reach out to the development team or check the embedded Knowledge Base for:
- Step-by-step workflow guides
- Best practices for role design
- Compliance framework mappings
- Troubleshooting & FAQs

# Getting Started with InterLock

Welcome to InterLock! This folder contains everything you need to understand and use the Snowflake governance tool.

## 📚 Documentation Map

**New to InterLock?** Start here:
1. [What is InterLock?](#what-is-interlock) (2 min read)
2. [Quickstart](./QUICKSTART.md) (10 min read)
3. [Getting Started Guide](./GETTING_STARTED.md) (full setup + deployment workflow)

**Want deeper understanding?**
- [Overview & Architecture](./INTERLOCK_OVERVIEW.md) (20 min read)
- [Architecture](../ARCHITECTURE.md) (current implementation + target evolution)
- [FAQ](./FAQ.md) (answers to common questions)

**Technical documentation?**
- See `Documentation/Blueprints/Technical-Functional-Specification.md` (internal, not in this repo) for the full spec
- See `Documentation/Blueprints/Project-Plan.md` (internal, not in this repo) for roadmap and timeline

---

## What is InterLock?

**InterLock** is a Snowflake governance and access control platform that simplifies:

| Challenge | InterLock Solution |
|-----------|-------------------|
| Managing complex role hierarchies | Visual role explorer + conflict detection |
| Provisioning/offboarding users safely | Step-by-step workflows with audit trail |
| Planning row-level security policies | Policy builder with compliance checking |
| Detecting unauthorized access drift | Automated scans + auto-remediation |
| Handling emergency access exceptions | Time-bound exceptions with approval flows |
| Compliance documentation | Auto-generated reports and role registers |

**In short**: No SQL required. Governance workflows with automatic audit logging.

---

## The 30-Second Tour

```
🏠 Home
├─ Setup wizard
├─ Demo mode data
└─ Governance overview

👥 RBAC
├─ Hierarchy explorer (visual roles)
├─ Template builder (reusable role designs)
└─ SoD workspace (conflict detection & exceptions)

📊 Data Governance
├─ Asset catalog
├─ Lineage visualization
└─ Sensitivity assessment

🏥 Health Checks
├─ Inactive user scanner
├─ Drift detector
└─ Auto-remediation tools

👤 User Management
├─ Provisioning (standard, service, admin, contractor)
├─ Offboarding workflows
├─ Authentication policies
└─ Credential management

🔒 Auth & Network
├─ IP-based access rules
├─ MFA & SSO policies
└─ Compliance rules

📈 Monitoring
├─ RBAC drift detection
├─ Audit trail viewer
└─ Health dashboard

🔌 Integrations
├─ Slack/Teams notifications
├─ Identity provider connectors
└─ Data tool orchestration

🔄 Migration Studio
├─ Legacy environment scanner
├─ Role import & normalization
└─ Dry-run & staged execution

📚 Templates
├─ Industry-specific role templates
├─ Compliance document generation
└─ Best practices library

📖 Knowledge Base
└─ Searchable help + training
```

---

## How to Use This Folder

### For a Colleague Asking "Tell Me About It"
Send them:
1. This README (you are here)
2. [Quickstart](./QUICKSTART.md)

Time: 15 minutes total.

### For a Team Member Getting Started
Send them:
1. [Quickstart](./QUICKSTART.md) - Learn what it does and run it locally
2. [Overview & Architecture](./INTERLOCK_OVERVIEW.md) - Understand the tech

Time: 45 minutes total.

### For a Developer Implementing Features
Send them:
- `Documentation/Blueprints/Technical-Functional-Specification.md` (internal, not in this repo) - Full spec
- See `src/` and `frontend/src/` for code structure

### For an Auditor or Compliance Officer
Send them:
- [Overview & Architecture](./INTERLOCK_OVERVIEW.md) - Understand capabilities
- Ask about role register export and audit trail features

---

## Quick Navigation

| Question | Document |
|----------|----------|
| "What does it do?" | This README or QUICKSTART.md |
| "How do I use it?" | QUICKSTART.md |
| "What's under the hood?" | INTERLOCK_OVERVIEW.md |
| "How do I...?" | FAQ.md |
| "What's the technical spec?" | `Documentation/Blueprints/Technical-Functional-Specification.md` (internal) |

---

## Current Status

### ✅ What Works Now
- All governance workflows in the UI
- Mock data for demos
- Audit logging
- Role hierarchy visualization
- Policy templating
- Exception management
- Health check scanning

### 🚧 What's Coming Soon
- Snowflake connector (live ingestion)
- Production database backend
- Actual policy execution
- Multi-user support

### 📋 See Also
- `Documentation/Blueprints/Technical-Functional-Specification.md` (internal, not in this repo) for full details

---

## Getting Help

1. **In the app**: Look for 📖 "Guide" buttons on any page
2. **Knowledge Base tab**: Searchable help library
3. **This folder**: Check QUICKSTART.md or FAQ.md
4. **Team**: Ask the InterLock development team

---

## Key Points to Remember

1. **Everything is audited**: Every action is logged automatically
2. **No SQL required**: All workflows are UI-driven
3. **Time-bound exceptions**: Emergency access can auto-revoke
4. **Compliance-ready**: Export role registers and audit trails for audits
5. **Demo mode**: Use mock data to explore before connecting to your account

---

## Next Steps

- ➡️ Read [QUICKSTART.md](./QUICKSTART.md)
- ➡️ Dive into [INTERLOCK_OVERVIEW.md](./INTERLOCK_OVERVIEW.md)

Welcome to InterLock! 🚀

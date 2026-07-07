# RBAC Template Architecture

## Overview

All RBAC templates now follow a **base + sector extensions** model, where each template shares a common set of base roles and adds sector-specific roles on top.

## Base Roles (Shared by All Templates)

Every template includes these 5 base roles:

| Role | Purpose | Hierarchy Position |
|------|---------|-------------------|
| `DATA_LAKE_ENGINEER` | Raw data ingestion and management | Top |
| `ENGINEER` | Data transformation and pipelines | Inherits from DATA_LAKE_ENGINEER |
| `ANALYST` | Data analysis and sandpit objects | Inherits from ENGINEER |
| `READER` | Read-only data access | Inherits from ANALYST |
| `METADATA` | Metadata-only operations | Parallel to all (for cataloging) |

### Base Grants (Shared by All Templates)

```
DATA_LAKE_ENGINEER
    ↓
ENGINEER
    ↓
ANALYST
    ↓
READER
```

This hierarchy ensures:
- **Consistency** across all sectors
- **Onboarding simplicity** — all users start with base roles
- **Governance efficiency** — audit one set of base definitions
- **Sector-independent operations** — data engineering, analysis, and reading work the same way in every sector

## Sector-Specific Templates

Each template adds 4-5 sector-specific roles that extend the base:

### 1. Data Platform Template

**Purpose:** General-purpose data platforms, data warehouses, analytics

**Sector Roles:**
- `DATA_PLATFORM__OWNER` — Platform administrator
- `DATA_PLATFORM__PIPELINE_ADMIN` — Orchestration and scheduling

**Hierarchy:**
```
DATA_PLATFORM__OWNER
    ├─ DATA_LAKE_ENGINEER (base hierarchy)
    └─ DATA_PLATFORM__PIPELINE_ADMIN
```

**Use Cases:**
- Data warehouses
- Data lakes
- Analytics platforms
- BI/reporting systems

---

### 2. Finance Template

**Purpose:** Financial institutions with Segregation of Duties (SoD) enforcement

**Sector Roles:**
- `FINANCE__CONTROLLER` — Authority and oversight
- `FINANCE__APPROVER` — Approves transactions (**cannot execute** — SoD)
- `FINANCE__EXECUTOR` — Executes trades (**cannot approve** — SoD)
- `FINANCE__AUDITOR` — Audit-only (no execution)

**Hierarchy:**
```
FINANCE__CONTROLLER
    ├─ FINANCE__APPROVER (SoD conflict with EXECUTOR)
    ├─ FINANCE__EXECUTOR (SoD conflict with APPROVER)
    ├─ FINANCE__AUDITOR
    └─ DATA_LAKE_ENGINEER (base hierarchy)
```

**SoD Rules:**
- ❌ APPROVER + EXECUTOR = **CONFLICT**
- ✅ APPROVER + AUDITOR = Allowed
- ✅ EXECUTOR + AUDITOR = Allowed

**Use Cases:**
- Financial institutions
- Payment processors
- Treasury operations
- Compliance-regulated finance teams

---

### 3. Healthcare Template

**Purpose:** Healthcare systems with HIPAA compliance

**Sector Roles:**
- `HEALTHCARE__ADMIN` — System administrator with compliance authority
- `HEALTHCARE__CLINICIAN` — Doctor/nurse with patient data access (PHI)
- `HEALTHCARE__PRIVACY_OFFICER` — HIPAA Privacy Officer
- `HEALTHCARE__AUDITOR` — Audit-only (explicitly excludes PHI)

**Hierarchy:**
```
HEALTHCARE__ADMIN
    ├─ HEALTHCARE__CLINICIAN (PHI access)
    ├─ HEALTHCARE__PRIVACY_OFFICER (compliance)
    ├─ HEALTHCARE__AUDITOR (no PHI access)
    └─ DATA_LAKE_ENGINEER (base hierarchy)
```

**HIPAA Safeguards:**
- All PHI access is audit-logged
- Clinician access restricted by role type
- Auditor access explicitly excludes PHI
- Privacy officer provides compliance oversight

**Use Cases:**
- Healthcare systems and EHRs
- Patient data platforms
- Clinical analytics
- Medical research

---

### 4. Government Template

**Purpose:** Government systems with FedRAMP compliance

**Sector Roles:**
- `GOVTECH__AUTHORIZING_OFFICIAL` — Final approval authority (AO)
- `GOVTECH__SYSTEM_OWNER` — Full system responsibility
- `GOVTECH__OPERATOR` — Day-to-day operations
- `GOVTECH__AUDITOR` — FedRAMP audit authority (independent)
- `GOVTECH__INCIDENT_RESPONDER` — Security incident response

**Hierarchy:**
```
GOVTECH__AUTHORIZING_OFFICIAL (top authority)
    ├─ GOVTECH__SYSTEM_OWNER
    │   ├─ GOVTECH__OPERATOR
    │   ├─ GOVTECH__INCIDENT_RESPONDER
    │   └─ DATA_LAKE_ENGINEER (base hierarchy)
    └─ GOVTECH__AUDITOR (independent)
```

**FedRAMP Controls:**
- Clear separation of duties (AO → Owner → Operator)
- Auditor independence (reports to AO, not System Owner)
- Incident response chain of command
- Full audit logging of all actions

**Use Cases:**
- Federal agencies
- Government contractors
- FedRAMP-certified systems
- Defense/intelligence systems

---

## Benefits of Base + Sector Model

| Benefit | Example |
|---------|---------|
| **No duplication** | ENGINEER role defined once, used in all templates |
| **Consistency** | All sectors have same ANALYST → READER hierarchy |
| **Onboarding** | New users get base roles first, then sector-specific roles |
| **Sector migration** | Users switching sectors keep base roles, only sector roles change |
| **Governance** | Compliance team audits one set of base definitions |
| **Scalability** | Easy to add new sector templates without changing base |

## Implementation Details

- **Base roles created in:** `_create_base_roles()`
- **Base grants created in:** `_create_base_grants()`
- **Each template function** combines base + sector roles and grants
- **Templates defined in:** `src/domain/rbac/template_definitions.py`

## Deployment

When deploying a template:

1. **Base roles are created first** (DATA_LAKE_ENGINEER, ENGINEER, ANALYST, READER, METADATA)
2. **Base grants are applied** (establishing the core hierarchy)
3. **Sector roles are created** (specific to the chosen template)
4. **Sector grants are applied** (connecting sector roles to base)

Users can then:
- Receive base roles to participate in standard data workflows
- Receive sector-specific roles to participate in sector-specific workflows
- Hold both simultaneously (e.g., ENGINEER + FINANCE__APPROVER)

## Future Extensions

This architecture makes it easy to add new sector templates:

1. Create a `create_<sector>_template()` function
2. Define sector-specific roles and grants
3. Combine with base roles/grants
4. Add to `get_all_templates()` and register TemplateType enum
5. No changes to existing templates required

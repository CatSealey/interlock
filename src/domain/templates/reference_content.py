"""Static reference content for Governance Templates.

This module holds *authored guidance* only (design guides, sector guidance,
control-framework requirement lists, checklists, training curriculum). None of
it reports on the state of the customer's environment: anything that would need
live data (compliance verdicts, review progress, role counts) is deliberately
absent and surfaced by the API as "not implemented" instead.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Built-in guides (Template Library + Best Practices)
# ---------------------------------------------------------------------------

RBAC_DESIGN_GUIDE = """# RBAC Design Guide

## 1. Introduction
Step-by-step guidance for designing Role-Based Access Control (RBAC) with the
InterLock governance framework.

## 2. Role hierarchy design patterns

### Pyramid pattern (recommended)
```
SYSADMIN (root)
  |-- ACCOUNT_ADMIN
  |-- DATABASE_OWNER
  |     |-- SCHEMA_OWNER
  |     |-- DATA_ENGINEER
  |     `-- DATA_ANALYST
  `-- APP_ADMIN
        |-- APP_PROD
        `-- APP_DEV
```

### Flat pattern
A single root with multiple parallel roles (ADMIN, ENGINEER, ANALYST, READER, APP).

### Hybrid pattern
Pyramid for administrative roles, flat for functional roles.

### Best practices
- Maximum 4 levels deep (reduces complexity)
- No circular dependencies
- Clear parent-child relationships
- Documented business purpose for each role
- Quarterly review and clean-up

## 3. Database role design
- Owner roles: full control
- Writer roles: insert/update/delete
- Reader roles: select only
- Metadata roles: system access

## 4. User provisioning procedures
1. User intake: name, department, manager, start date, user type, required access.
2. Role assignment: map job function to roles, check SoD conflicts, document justification.
3. Validation: test access, verify RLS and masking policies, create audit entry.
4. Documentation: record in the role register, record approval, set review date (90 days).

## 5. Naming conventions
Use `prefix__type__level` and keep parent-child relationships explicit.
"""

RLS_IMPLEMENTATION_GUIDE = """# Row-Level Security (RLS) Implementation Guide

## When to use RLS vs masking
**Use RLS** when different users need different ROWS of the same table
(a sales rep sees only their territory).

**Use masking** when all users see the same ROWS but different COLUMN values
(everyone sees the employee list, salary is masked for non-HR).

## Predicate design patterns

### Department-based access
```sql
CREATE ROW ACCESS POLICY RAP_EMPLOYEE_DEPT
AS (DEPT_ID varchar) RETURNS boolean ->
  EXISTS (SELECT 1 FROM EMPLOYEE_HIERARCHY WHERE DEPT_ID = CURRENT_DEPT_ID());
```

### User-owned records
```sql
CREATE ROW ACCESS POLICY RAP_USER_OWNED
AS (OWNER_USER_ID varchar) RETURNS boolean ->
  CURRENT_USER() = OWNER_USER_ID OR IS_ADMIN_ROLE();
```

## Performance considerations
1. Keep predicates simple; avoid subqueries where possible.
2. Make sure filter columns are well clustered or indexed.
3. Test with representative data volume.
4. Review query plans to verify filtering happens early.

## Best practices
- Apply policies to sensitive tables first.
- Document policy intent and maintenance requirements.
- Review quarterly for performance impact.
- Coordinate with masking policies to avoid conflicts.
"""

SOD_FRAMEWORK_GUIDE = """# Segregation of Duties (SoD) Framework

## Industry conflict matrices

### Finance
- APPROVER cannot be PAYER
- RECONCILER cannot be RECORDER
- INITIATOR cannot be APPROVER

### Manufacturing
- PURCHASING cannot be RECEIVING
- RECEIVING cannot be INVOICING
- INVENTORY cannot be COST_ACCOUNTING

### Healthcare
- PRESCRIBER cannot be DISPENSER (except in emergency)
- BILLING cannot be QUALITY_AUDIT
- RECORDS_KEEPER cannot be DATA_ANALYST

## Exception process
1. Request with business justification and risk assessment.
2. Dual approval: business owner and compliance officer.
3. Expiration: hard deadline (maximum 90 days), reviewed quarterly.
4. Monitoring: enhanced logging during the exception period.
5. Review: auditor confirms the exception is still necessary.

## Audit procedures
- Monthly SoD violation scan
- Quarterly exception review
- Annual policy effectiveness audit
- Investigate new violations within 24 hours
"""

ROLE_HIERARCHY_PATTERNS = """# Role Hierarchy Design Patterns

## Pattern 1: Pyramid (recommended)
```
SYSADMIN (root)
  |-- ACCOUNT_ADMIN
  `-- DATABASE_OWNER
        |-- SCHEMA_OWNER
        `-- DATA_ENGINEER
              `-- DATA_ANALYST
```

## Pattern 2: Flat
```
SYSADMIN (root)
  |-- ADMIN  |-- ENGINEER  |-- ANALYST  |-- READER  |-- APP  |-- CUSTOM
```

## Pattern 3: Hybrid
Combine both: pyramid for administration, flat for functional roles.

## Best practices
- Maximum 4 levels deep
- Clear parent-child relationships
- No circular dependencies
- Document business purpose
- Quarterly review for clean-up
"""

GUIDES: list[dict[str, Any]] = [
    {
        "id": "rbac-design",
        "title": "RBAC Design Guide",
        "description": "Role hierarchy patterns, database roles and user provisioning procedure.",
        "type": "RBAC Patterns",
        "sector": "All Industries",
        "template_type": "RBAC_DESIGN",
        "toc": [
            "Introduction to RBAC",
            "Role hierarchy design patterns",
            "Database role design",
            "User provisioning procedures",
            "Naming conventions",
        ],
        "content": RBAC_DESIGN_GUIDE,
    },
    {
        "id": "rls-implementation",
        "title": "RLS Implementation Guide",
        "description": "When to use RLS vs masking, predicate patterns and performance.",
        "type": "RLS Examples",
        "sector": "All Industries",
        "template_type": "RLS_IMPLEMENTATION",
        "toc": ["RLS vs masking", "Predicate patterns", "Performance", "Best practices"],
        "content": RLS_IMPLEMENTATION_GUIDE,
    },
    {
        "id": "sod-framework",
        "title": "SoD Framework Guide",
        "description": "Conflict matrices, exception process and audit procedures.",
        "type": "SoD Matrices",
        "sector": "Multi-sector",
        "template_type": "SOD_FRAMEWORK",
        "toc": ["Conflict matrices", "Exception process", "Audit procedures"],
        "content": SOD_FRAMEWORK_GUIDE,
    },
    {
        "id": "role-hierarchy-patterns",
        "title": "Role Hierarchy Design Patterns",
        "description": "Pyramid, flat and hybrid role hierarchy patterns.",
        "type": "RBAC Patterns",
        "sector": "All Industries",
        "template_type": "RBAC_DESIGN",
        "toc": ["Pyramid", "Flat", "Hybrid", "Best practices"],
        "content": ROLE_HIERARCHY_PATTERNS,
    },
]

# Library items that appear in the UI but need live data / have no content.
UNAVAILABLE_GUIDES: list[dict[str, str]] = [
    {
        "id": "security-assurance-statement",
        "title": "Security & Risk Assurance Statement",
        "reason": (
            "Not yet implemented: the statement requires live RBAC/RLS/SoD/health metrics "
            "and must not be generated from placeholder figures."
        ),
    },
    {
        "id": "faq",
        "title": "FAQ: Access Control Questions",
        "reason": "Not yet implemented: no authored content exists yet.",
    },
    {
        "id": "glossary",
        "title": "Glossary of Governance Terms",
        "reason": "Not yet implemented: no authored content exists yet.",
    },
    {
        "id": "pitfalls",
        "title": "Common Pitfalls & Solutions",
        "reason": "Not yet implemented: no authored content exists yet.",
    },
]

# ---------------------------------------------------------------------------
# Sector guidance
# ---------------------------------------------------------------------------

SECTORS: list[dict[str, Any]] = [
    {
        "id": "healthcare",
        "name": "Healthcare",
        "title": "Healthcare: HIPAA-compliant RBAC",
        "frameworks": ["HIPAA"],
        "summary": "Minimum-necessary access to PHI with full audit logging.",
        "role_templates": [
            {
                "role": "Clinical Admin",
                "purpose": "View all patient records, manage discharge",
                "controls": "Real-time audit; no masking",
            },
            {
                "role": "Clinical Viewer",
                "purpose": "Assigned patient records only (RLS by department)",
                "controls": "Real-time audit; SSN masked",
            },
            {
                "role": "Clinical Editor",
                "purpose": "Update clinical notes for assigned patients",
                "controls": "Real-time audit; SSN masked",
            },
            {
                "role": "Admin - Billing",
                "purpose": "Billing and insurance records only",
                "controls": "Daily audit",
            },
            {
                "role": "Admin - HR",
                "purpose": "Employee data and benefits",
                "controls": "Daily audit; SSN masked",
            },
            {
                "role": "ETL - Clinical Data",
                "purpose": "Extract/load clinical data",
                "controls": "Per-job audit; all PHI masked",
            },
            {
                "role": "Analytics - de-identified",
                "purpose": "Analytics on de-identified data",
                "controls": "Weekly audit; full de-identification",
            },
        ],
        "guidance": [
            "Minimum necessary: staff see only assigned patients and relevant data elements.",
            "Log every PHI access and failed attempt with timestamp, user and action.",
            "Retain access logs for 6+ years; review unusual access patterns monthly.",
            "Breach: alert immediately, start investigation within 24 hours, "
            "notify affected patients within 60 days if confirmed.",
        ],
        "health_check_focus": [
            "PHI tables protected by row access and masking policies",
            "Audit logging enabled for PHI access",
            "Quarterly role review by the privacy officer",
        ],
    },
    {
        "id": "finance",
        "name": "Finance",
        "title": "Finance: SOX-compliant RBAC",
        "frameworks": ["SOC2", "PCI_DSS"],
        "summary": "Built-in segregation of duties between trading, approval, risk and audit.",
        "role_templates": [
            {
                "role": "Trader - Equities",
                "purpose": "Execute equity trades (cannot approve own)",
                "controls": "SoD: TRADER vs APPROVER",
            },
            {
                "role": "Approver - Equities",
                "purpose": "Approve equity trades (cannot execute)",
                "controls": "SoD: APPROVER vs TRADER",
            },
            {
                "role": "Approver - Risk",
                "purpose": "Approve based on risk parameters",
                "controls": "SoD: APPROVER vs RISK_MANAGER",
            },
            {
                "role": "Risk Manager",
                "purpose": "Monitor limits, flag violations",
                "controls": "SoD: APPROVER, TRADER",
            },
            {
                "role": "Auditor",
                "purpose": "Read-only audit-trail access",
                "controls": "SoD: AUDITOR vs OPERATIONS",
            },
            {
                "role": "Reconciler",
                "purpose": "Daily reconciliation of trades vs cash",
                "controls": "SoD: RECONCILER vs RECORDER",
            },
        ],
        "guidance": [
            "Critical conflicts (blocked): TRADER/APPROVER, RECONCILER/RECORDER, "
            "AUDITOR/OPERATIONS.",
            "High conflicts (require approval): TRADER/COMPLIANCE_REVIEWER, APPROVER/RISK_MANAGER.",
            "Log every trade, approval and reconciliation action; capture before/after state.",
            "Retain audit logs for at least 7 years.",
        ],
        "health_check_focus": [
            "No active critical SoD conflicts",
            "Approved SoD exceptions have unexpired dates",
            "Audit logging retained 7+ years",
        ],
    },
    {
        "id": "manufacturing-retail",
        "name": "Manufacturing/Retail",
        "title": "Manufacturing/Retail: organisational hierarchy to RBAC",
        "frameworks": ["SOC2", "PCI_DSS"],
        "summary": "Department-based roles with supplier-scoped external access.",
        "role_templates": [
            {"role": "Buyer", "purpose": "Create purchase orders", "controls": "Procurement"},
            {"role": "Approver", "purpose": "Approve POs within budget", "controls": "Procurement"},
            {
                "role": "Inventory Manager",
                "purpose": "Adjust stock, manage warehouses",
                "controls": "Inventory",
            },
            {
                "role": "Inventory Clerk",
                "purpose": "Record receipts/shipments",
                "controls": "Inventory",
            },
            {
                "role": "Supplier Manager",
                "purpose": "Manage supplier master data",
                "controls": "Supply chain",
            },
            {"role": "Logistics Manager", "purpose": "Track shipments", "controls": "Supply chain"},
        ],
        "guidance": [
            "Map org-chart departments to role families (Procurement, Inventory, Supply chain).",
            "Suppliers access only their own contracts and orders (RLS by SUPPLIER_ID).",
            "Mask supplier pricing for non-procurement; hide internal margin from suppliers.",
            "Audit all access to supplier data.",
        ],
        "health_check_focus": [
            "Supplier RLS policy present on supplier-facing tables",
            "Cost/margin columns masked for non-procurement roles",
        ],
    },
    {
        "id": "government",
        "name": "Government/Public",
        "title": "Government/Public: classification-based access control",
        "frameworks": ["FEDRAMP", "ISO27001"],
        "summary": "Clearance levels, need-to-know and FedRAMP/NIST control alignment.",
        "role_templates": [
            {
                "role": "Unclassified reader",
                "purpose": "Cleared employees, standard handling",
                "controls": "Standard audit trail",
            },
            {
                "role": "Secret reader",
                "purpose": "Secret+ clearance",
                "controls": "Monthly access audit",
            },
            {
                "role": "Top Secret reader",
                "purpose": "TS clearance and need-to-know",
                "controls": "Real-time logging; weekly audit",
            },
            {
                "role": "Compartment reader",
                "purpose": "Program-specific compartment",
                "controls": "Per-access approval by custodian",
            },
        ],
        "guidance": [
            "Users access only data required for their role; project assignment controls access.",
            "Quarterly review by the data owner; log and escalate denials.",
            "FedRAMP/NIST controls: AC-2, AC-3, AC-6, AC-7, AU-2, AU-12.",
        ],
        "health_check_focus": [
            "Classification labels applied to sensitive assets",
            "Quarterly access review completed",
        ],
    },
]

# ---------------------------------------------------------------------------
# Access review
# ---------------------------------------------------------------------------

ACCESS_REVIEW_CHECKLIST: list[dict[str, str]] = [
    {
        "category": "User Access",
        "item": "For each user: verify roles are still appropriate for job function",
        "owner": "User's Manager",
        "target": "100%",
    },
    {
        "category": "User Access",
        "item": "For each user: confirm manager approval for continued access",
        "owner": "Compliance Officer",
        "target": "100%",
    },
    {
        "category": "User Access",
        "item": "For each user: verify no dormant accounts (>90 days inactive)",
        "owner": "Security Officer",
        "target": "100%",
    },
    {
        "category": "Role Validity",
        "item": "For each role: verify at least one user/app still needs it",
        "owner": "Role Owner",
        "target": "100%",
    },
    {
        "category": "Role Validity",
        "item": "For each role: validate purpose and justification still valid",
        "owner": "Data Steward",
        "target": "100%",
    },
    {
        "category": "SoD Exceptions",
        "item": "For each SoD exception: verify still necessary and justified",
        "owner": "Compliance Officer",
        "target": "100%",
    },
    {
        "category": "SoD Exceptions",
        "item": "For each SoD exception: confirm expiration date (max 90 days)",
        "owner": "CISO",
        "target": "100%",
    },
    {
        "category": "Change Approval",
        "item": "For each access change: verify approval chain was followed",
        "owner": "Audit",
        "target": "100%",
    },
    {
        "category": "Change Approval",
        "item": "For each access change: confirm business justification documented",
        "owner": "Audit",
        "target": "100%",
    },
]

# ---------------------------------------------------------------------------
# Compliance frameworks (requirements only - no pass/fail verdicts)
# ---------------------------------------------------------------------------

COMPLIANCE_FRAMEWORKS: list[dict[str, Any]] = [
    {
        "id": "SOC2",
        "name": "SOC 2 Type II",
        "controls": [
            {
                "ref": "CC6.1",
                "title": "Logical and physical access controls",
                "evidence": [
                    "RBAC role definitions export",
                    "Role hierarchy validation",
                    "SoD conflict matrix",
                    "RLS policy list",
                ],
            },
            {
                "ref": "CC7.2",
                "title": "Audit logging and monitoring",
                "evidence": [
                    "Audit trail export (last 90 days)",
                    "Retention policy (3 years minimum)",
                ],
            },
            {
                "ref": "CC8.1",
                "title": "Change management",
                "evidence": ["Change request log", "Approval chain records", "Before/after state"],
            },
        ],
    },
    {
        "id": "HIPAA",
        "name": "HIPAA",
        "controls": [
            {
                "ref": "45 CFR 164.308(a)(3)",
                "title": "Workforce security",
                "evidence": ["PHI access role definitions", "Quarterly role review records"],
            },
            {
                "ref": "45 CFR 164.312(b)",
                "title": "Audit controls",
                "evidence": [
                    "PHI access logs (6+ years retention)",
                    "Breach investigation procedure",
                ],
            },
        ],
    },
    {
        "id": "GDPR",
        "name": "GDPR",
        "controls": [
            {
                "ref": "Art. 5(1)(f)",
                "title": "Integrity and confidentiality",
                "evidence": ["Access control policy", "Masking policy list"],
            },
            {
                "ref": "Art. 30",
                "title": "Records of processing",
                "evidence": ["Data asset catalog", "Retention schedule"],
            },
        ],
    },
    {
        "id": "PCI_DSS",
        "name": "PCI-DSS",
        "controls": [
            {
                "ref": "Req. 7",
                "title": "Restrict access by business need to know",
                "evidence": ["Role definitions", "Privileged access review"],
            },
            {
                "ref": "Req. 10",
                "title": "Log and monitor all access",
                "evidence": ["Audit trail export", "Log review records"],
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

TRAINING_ONBOARDING: list[dict[str, str]] = [
    {
        "phase": "Week 1",
        "task": "Understanding RBAC model & naming conventions",
        "material": "RBAC Design Guide",
        "guide_id": "rbac-design",
        "duration": "4 hours",
    },
    {
        "phase": "Week 1",
        "task": "Understanding RLS & when to apply it",
        "material": "RLS Implementation Guide",
        "guide_id": "rls-implementation",
        "duration": "2 hours",
    },
    {
        "phase": "Week 1",
        "task": "Understanding SoD & conflict detection",
        "material": "SoD Framework Guide",
        "guide_id": "sod-framework",
        "duration": "3 hours",
    },
    {
        "phase": "Week 2",
        "task": "First access request: file & approve",
        "material": "Change Requests tab",
        "guide_id": "",
        "duration": "2 hours",
    },
    {
        "phase": "Week 2",
        "task": "Shadow: monitoring & escalation procedures",
        "material": "Monitoring page",
        "guide_id": "",
        "duration": "4 hours",
    },
    {
        "phase": "Week 3",
        "task": "First health check: run & interpret results",
        "material": "Health page",
        "guide_id": "",
        "duration": "3 hours",
    },
    {
        "phase": "Week 3",
        "task": "First monitoring alert: detect & resolve",
        "material": "Monitoring page",
        "guide_id": "",
        "duration": "2 hours",
    },
    {
        "phase": "Week 4",
        "task": "Governance fundamentals review",
        "material": "Best Practices library",
        "guide_id": "role-hierarchy-patterns",
        "duration": "1 hour",
    },
]

TRAINING_SCENARIOS: list[dict[str, Any]] = [
    {"id": "create-deploy-role", "title": "Create & deploy a simple role",
     "steps": ["Create role PRACTICE__ENGINEER__DEV", "Assign a practice user",
               "Test access to a sandbox database"],
     "expected": "User gains access"},
    {"id": "sod-conflict", "title": "Detect & resolve an SoD conflict",
     "steps": ["User holds an APPROVER role", "Request the TRADER role",
               "Expect the request to be blocked", "Request an exception with two signatures"],
     "expected": "Exception approved and role granted"},
    {"id": "health-check", "title": "Run a health check & fix issues",
     "steps": ["Run the compliance scan", "Review findings", "Remediate orphaned roles"],
     "expected": "Health score improves"},
]

TRAINING_UNAVAILABLE: list[str] = [
    "Video training library is not yet implemented (no hosted video content).",
    "Hands-on practice environment provisioning is not yet implemented.",
    "Learner progress/status tracking is not yet implemented.",
]

# Governance Guides & Client Templates

## Overview

Comprehensive, customizable governance templates and guides that help clients implement and maintain security governance frameworks. All templates are sector-specific (currently healthcare-focused but adaptable to any regulated industry) and provide both guidance documents and implementation checklists.

---

## Template Categories

### 1. RBAC Governance Guide & Template

**Purpose:** Establish standardized, documented approach to Role-Based Access Control

**Who Should Use:**
- All organizations
- Required for regulated industries (healthcare, finance, etc.)
- Essential for any organization with >10 users

**Template Contents:**

**Part 1: Guide Document**
- Executive summary of RBAC principles
- Business benefits (security, compliance, audit trail)
- High-level RBAC architecture
- Role naming conventions
- Access level definitions (OWNER, WRITER, READER, METADATA)
- Approval workflows for access changes
- Quarterly review process
- Incident response procedures

**Part 2: Implementation Templates**

**Template 2a: Role Definition Register**
- Table with columns:
  - Role Name
  - Role Description
  - Typical Users (job titles)
  - Databases/Schemas Accessed
  - Access Level per location
  - Business Owner
  - Approval Status
  - Last Review Date
- Pre-populated with example roles (ANALYST, ENGINEER, READER)
- Instructions for adding custom roles

**Template 2b: User Access Assignment**
- Table with columns:
  - User Name
  - Email
  - Employee Type (Full-time, Contractor, Partner)
  - Assigned Role(s)
  - Effective Date
  - Expiration Date (if temporary)
  - Business Justification
  - Manager Approval
  - Security Approval
- Instructions for quarterly review
- Offboarding checklist

**Template 2c: Access Change Request Form**
- Request type: Grant new access, revoke access, modify access
- Requestor details
- User details (who is requesting access)
- Role(s) requested
- Business justification (why)
- Duration (permanent or temporary)
- Cost center allocation
- Manager approval
- Security review
- Implementation date
- Confirmation of completion

**Template 2d: Quarterly Access Review Checklist**
- Checklist items:
  - [ ] All current user access documented
  - [ ] Identify inactive users (no login in 60+ days)
  - [ ] Verify access matches current role/job title
  - [ ] Remove access for terminated employees
  - [ ] Remove access for employees on leave
  - [ ] Review contractor access for expiration
  - [ ] Compare to previous quarter for changes
  - [ ] Report to audit committee
  - [ ] Sign-off by Security and Management

**Template 2e: Bespoke Role Approval Form**
- (For exceptions that don't fit standard roles)
- Role name and description
- Business justification
- Requested permissions
- Affected databases/schemas
- Security risk assessment
- Executive approval
- Review frequency
- Sunset date (if temporary)

---

### 2. RLS (Row-Level Security) Governance Guide & Template

**Purpose:** Implement row-level access controls for sensitive data (PII, regulated data)

**Applicability:**
- Healthcare: Patient data, clinical records, billing
- Finance: Account numbers, trading data, employee compensation
- Any organization handling PII/regulated data

**Why RLS:**
- Prevent analysts from seeing all customer data
- Restrict clinicians to patients assigned to them
- Ensure financial data visible only to approved roles
- Audit trail of who accessed which records

**Template Contents:**

**Part 1: Guide Document**
- RLS concepts and architecture
- When to use RLS vs RBAC vs Segregation of Duties
- Row access policy patterns
- Determinant column approach (e.g., ASSIGNED_CLINICIAN)
- Common mistakes to avoid
- Performance considerations

**Part 2: Implementation Templates**

**Template 2a: Sensitive Data Inventory**
- Table with columns:
  - Database
  - Schema
  - Table Name
  - Sensitivity Level (PII, PHI, Financial, etc.)
  - Determinant Column(s) (how to filter)
  - Who Should See What (role → value mapping)
  - Classification Reason
  - Data Owner
  - Compliance Requirement
- Instructions: Identify all tables needing row-level security
- Example: PATIENT table with ASSIGNED_CLINICIAN determinant

**Template 2b: RLS Policy Design**
- For each sensitive table:
  - Policy Name (RLS_PATIENT_DATA)
  - Target Table (CLINICAL.PATIENT)
  - Determinant Column (ASSIGNED_CLINICIAN)
  - Roles with Access (CLINICIAN, CLINICAL_ADMIN)
  - Access Rules:
    - CLINICIAN: Can only see rows where ASSIGNED_CLINICIAN = CURRENT_USER()
    - CLINICAL_ADMIN: Can see all rows
  - Policy SQL (template provided)
  - Testing checklist
  - Expected impact on query performance

**Template 2c: RLS Testing & Validation Checklist**
- [ ] Policy created and attached to table
- [ ] Test: User sees only expected rows
- [ ] Test: User cannot see restricted rows (test security)
- [ ] Test: Admin role can see all rows
- [ ] Test: Query performance acceptable
- [ ] Test: INSERT/UPDATE/DELETE with policy
- [ ] Audit log shows policy enforcement
- [ ] Documentation updated
- [ ] Stakeholder sign-off

**Template 2d: Access Mapping**
- Detailed table of:
  - Role
  - Access Type (All rows, Assigned only, Department only)
  - Example Policy Rule
  - Use Case
- Example mappings for healthcare:
  - PATIENT_CLINICIAN: Can see patients assigned to them
  - DEPARTMENT_MANAGER: Can see all patients in department
  - CLINICAL_DIRECTOR: Can see all patients in facility
  - AUDITOR: Can see audit trail only, no clinical data

**Template 2e: Sensitive Data Request Form**
- For requests to access additional rows:
  - User requesting
  - Specific records/patients needed
  - Business justification
  - Duration (temporary or permanent)
  - Approval from data owner
  - Security review
  - Implementation (temporary exception vs. policy change)
  - Audit logging

---

### 3. Role Register Guide & Template

**Purpose:** Maintain a comprehensive, auditable registry of all roles and permissions

**Value:**
- Single source of truth for who can access what
- Audit trail of access decisions
- Compliance evidence for regulators
- Quick reference for security investigations
- Onboarding checklist for new staff

**Template Contents:**

**Part 1: Guide Document**
- Why role registry matters
- What information to track
- Who maintains the registry (Security team, Data Governance)
- Update frequency (when new access granted, quarterly review)
- Access to registry (read-only for all, write access for admins)

**Part 2: Implementation Templates**

**Template 2a: Role Master Register**
- Comprehensive table with columns:
  - Role ID (system-generated)
  - Role Name (standard naming convention)
  - Role Category (ANALYST, ENGINEER, MANAGER, etc.)
  - Description
  - Parent Role (if applicable)
  - Permissions (DATABASE_X, SCHEMA_Y)
  - Number of Users in Role
  - Created Date
  - Last Modified Date
  - Last Reviewed Date
  - Next Review Due
  - Owner (who approves changes)
  - Retirement Status (Active, Inactive, Planned sunset)
- Can be Excel, Google Sheets, or Snowflake table
- Read-only access to organization
- Write access for Security team only

**Template 2b: User Access Snapshot**
- Periodic report (quarterly) showing:
  - Each user
  - Roles assigned
  - Effective date
  - Expiration date
  - Last login date
  - Databases/schemas accessible
  - Data owner/business manager
  - Access approved by
  - Compliance status

**Template 2c: Role Change Log**
- Audit trail of all role modifications:
  - Date
  - Change Type (Role created, User granted, Permission added, Role deleted)
  - Changed By (who made the change)
  - Details of change
  - Approval record
  - Implementation date
  - Verification (confirmed working)

**Template 2d: Access Approval Workflow**
- Form for documenting access decisions:
  - Request date
  - Requested access
  - Business justification
  - Manager approval
  - Security review
  - Data owner approval
  - Approval date
  - Implementor
  - Implementation date
  - Verification date
- Archived for compliance

**Template 2e: Role Retirement Process**
- Checklist for decommissioning roles:
  - [ ] Role no longer needed
  - [ ] All users migrated to new role
  - [ ] Verify no users still in role
  - [ ] Remove permissions
  - [ ] Archive role in registry
  - [ ] Communicate retirement to org
  - [ ] Document reason for retirement
  - [ ] Final sign-off

---

### 4. Segregation of Duties (SoD) Guide & Template

**Purpose:** Prevent conflicts of interest by separating incompatible roles

**Applicability:**
- Finance: Traders cannot approve their own trades
- Healthcare: Prescribers cannot administer own medications (clinical systems)
- Healthcare: Provider cannot bill for own services
- Any organization with fraud risk

**Why SoD Matters:**
- Compliance requirement for regulated industries
- Prevents rogue admin scenarios
- Reduces fraud risk
- Audit requirement

**Template Contents:**

**Part 1: Guide Document**
- SoD concepts and compliance requirements
- Common role conflicts in healthcare
- Common role conflicts in finance
- SoD enforcement strategies
- Exception handling (break-glass procedures)
- Monitoring and detection
- Incident response

**Part 2: Implementation Templates**

**Template 2a: SoD Conflict Matrix**
- Table with columns:
  - Conflict ID
  - Role A
  - Role B
  - Why They Conflict (describe incompatibility)
  - Industry Requirement (HIPAA, SOX, etc.)
  - Risk Level (Low, Medium, High, Critical)
  - Enforcement Method (Automated, Manual review, Periodic audit)
  - Exception Allowed? (Yes/No)
- Examples:
  - TRADER and TRADE_APPROVER (finance)
  - CLINICIAN and MEDICAL_BILLER (healthcare)
  - PRESCRIBER and PHARMACIST_DISPENSER (pharmacy)
  - DATA_ANALYST and DATA_AUDITOR (any)

**Template 2b: User SoD Compliance Report**
- Periodic report (monthly/quarterly) showing:
  - Each user
  - Roles assigned
  - Any conflicting role pairs
  - Risk assessment
  - Remediation required
  - Current status

**Template 2c: SoD Exception Request Form**
- For justified violations (rare):
  - User name
  - Conflicting roles
  - Business justification
  - Risk mitigation (e.g., "Audited daily")
  - Exception duration (must have end date)
  - Approval from:
    - Compliance Officer
    - Executive Sponsor
    - Risk Committee
  - Periodic review (monthly minimum)
  - Sunset date (no permanent exceptions)

**Template 2d: SoD Monitoring Checklist**
- [ ] All role conflicts documented
- [ ] Enforcement mechanism in place
- [ ] Monthly report generated
- [ ] Any violations identified?
  - [ ] If yes: Request remediation
  - [ ] If yes: Verify remediation completed
- [ ] Exceptions reviewed (still valid?)
- [ ] Audit evidence compiled
- [ ] Report to compliance/audit

**Template 2e: SoD Incident Response**
- When someone obtains conflicting roles:
  - Investigate how/why (process failure?)
  - Immediate action: Revoke conflicting role
  - Notify user's manager and compliance
  - Determine if risk materialized (did they misuse?)
  - Root cause analysis
  - Process improvement
  - Communication to audit committee

---

### 5. Security & Risk Assurance Statement

**Purpose:** Comprehensive security posture documentation for compliance/audits

**Use Case:**
- Provide to auditors/regulators
- Evidence of security governance
- Public communication about security
- Compliance certification (SOC 2, ISO 27001, HIPAA, etc.)

**Template Contents:**

**Section 1: Executive Summary**
- Organization's security commitment
- Key security principles
- Risk management approach
- Compliance certifications

**Section 2: Organizational Controls**
- Access Control Framework
  - User provisioning/deprovisioning processes
  - Role structure and naming conventions
  - Approval workflows
  - Periodic access reviews
  - Dual approval for high-risk changes
- Authentication & MFA
  - SSO integration (if applicable)
  - MFA enforcement
  - Password policy
  - Session management
- Data Governance
  - Data classification
  - Sensitive data handling
  - Retention policies
  - Encryption (at-rest, in-transit)

**Section 3: Technical Controls**
- Network Security
  - Network rules and policies
  - IP whitelisting
  - Private Link/VPN
- Data Security
  - Row-level security policies
  - Database role structure
  - Encryption mechanisms
  - Data masking (if applicable)
- Infrastructure
  - Audit logging
  - Monitoring and alerting
  - Incident response
  - Disaster recovery

**Section 4: Monitoring & Compliance**
- Continuous Monitoring
  - RBAC drift detection
  - Unauthorized access detection
  - Sensitive data access tracking
  - Periodic access reviews
- Incident Management
  - Incident detection
  - Investigation process
  - Remediation
  - Notification procedures
- Audit Trail
  - Query history retention
  - Login history
  - Change logs
  - Compliance reporting

**Section 5: Governance Structure**
- Roles and Responsibilities
  - Security team
  - Data governance team
  - Business owners
  - Compliance officer
- Decision-Making Processes
  - Access request approval
  - Exception handling
  - Change management
  - Risk assessment

**Section 6: Compliance & Certifications**
- Applicable regulations
- How controls map to requirements
- Certification status
- External audit results

**Section 7: Risk Assessment**
- Key risks identified
- Mitigating controls
- Residual risk acceptance
- Risk monitoring process

---

## Sector-Specific Adaptations

### Healthcare Sector

**Additional Focus:**
- HIPAA compliance (PHI protection)
- Patient privacy (PII safeguards)
- Clinical role segregation
- Audit requirements (access to patient data)
- Minimum necessary principle

**Healthcare-Specific Role Examples:**
- CLINICIAN_CARDIOLOGIST: Access to cardiology patient records only (RLS)
- CLINICAL_DIRECTOR: Full access to all patients in facility
- MEDICAL_BILLER: Access to billing data, not clinical (RLS by department)
- PHARMACIST: Access to medication records (RLS by patient assignment)
- AUDITOR: Read-only access to audit logs, no clinical data

**Healthcare SoD Examples:**
- CLINICIAN cannot be MEDICAL_BILLER (conflict of interest)
- PRESCRIBER cannot DISPENSE (clinical systems)
- ADMITTING_OFFICER cannot be PRIMARY_CLINICIAN (separation of duties)

**Healthcare Compliance Requirements:**
- Every access to patient data must be logged
- Only accessed if clinically necessary
- Annual security training required
- Breach reporting (within 60 days)
- Risk assessment documented

---

### Finance Sector

**Additional Focus:**
- SOX compliance (Sarbanes-Oxley)
- Segregation of duties (trading, approval, settlement)
- Trading compliance
- Account reconciliation
- Quarterly/annual audits

**Finance-Specific Role Examples:**
- TRADER: Can execute trades
- TRADE_APPROVER: Can approve trades (different from trader)
- SETTLEMENT_OFFICER: Can settle trades
- FINANCIAL_ANALYST: Read-only access to financial data
- CFO: Full access with audit trail
- EXTERNAL_AUDITOR: Read-only, specific periods

**Finance SoD Examples:**
- TRADER cannot APPROVE_OWN_TRADES
- TRADE_PREPARER cannot RECONCILE_TRADES
- ACCOUNTANT cannot AUTHORIZE_PAYMENTS
- CASH_MANAGER cannot be BANK_RECONCILER

**Finance Compliance Requirements:**
- Dual approval for transactions above threshold
- Daily reconciliation
- Monthly closing process
- Quarterly audit
- Immediate notification of exceptions

---

### Manufacturing/Retail Sector

**Additional Focus:**
- Supply chain visibility
- Inventory integrity
- Pricing controls
- Store/facility management hierarchy

**M&R-Specific Role Examples:**
- WAREHOUSE_MANAGER: Can adjust inventory, assign stock
- REGIONAL_MANAGER: Can see all stores in region, adjust pricing
- STORE_MANAGER: Can see own store only
- PURCHASING_AGENT: Can create purchase orders
- ACCOUNTS_PAYABLE: Can approve payments (if above threshold)

**M&R SoD Examples:**
- PURCHASING cannot APPROVE_OWN_PURCHASES
- WAREHOUSE_MANAGER cannot RECONCILE_INVENTORY (separate counting function)
- STORE_MANAGER limited to own store data

---

## Implementation Roadmap in InterLock

### Guided Setup Experience

**Step 1: Select Industry**
- InterLock prompts: "Which industry?"
- Healthcare, Finance, Manufacturing, Retail, Other
- Loads sector-specific templates

**Step 2: Customize Templates**
- Review pre-populated templates
- Modify role definitions
- Add custom roles
- Define SoD conflicts
- Mark sensitive data types

**Step 3: Generate Documents**
- Download Word/PDF versions of guides
- Print for manual signing (if needed)
- Share with stakeholders

**Step 4: Implementation**
- Use templates to populate control tables
- InterLock walks through each template
- Validates completeness
- Generates implementation checklists

**Step 5: Distribution & Training**
- Generate staff handouts
- Share guides with employees
- Create onboarding checklist
- Training materials for admins

**Step 6: Ongoing Maintenance**
- Quarterly review reminders
- Template update when processes change
- Archive previous versions
- Compliance reporting based on templates

---

## Document Export & Formatting

InterLock provides multiple export formats:

- **Word (.docx):** For editing and signing
- **PDF:** For distribution and archival
- **HTML:** For online publishing
- **Markdown:** For internal wiki/documentation
- **Excel:** For templates and data tables
- **CSV:** For data import/export

---

## Related Features

- **RBAC System:** Guides direct the control table structure
- **User Management:** Templates document user types and provisioning
- **Monitoring & Compliance:** Guides define what to monitor
- **Governance (RLS/SOD):** Guides define policies and enforcement


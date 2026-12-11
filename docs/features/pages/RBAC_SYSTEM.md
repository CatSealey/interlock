# Standardised RBAC via Database Roles - Complete Implementation

## Overview

A comprehensive, production-grade Role-Based Access Control (RBAC) system using the platform's database-role feature (Snowflake database roles in the reference implementation). This system provides a centralized, scalable approach to managing access across entire platform accounts with automation, drift detection, and compliance monitoring.

The system uses a **state-driven approach** where a set of control tables define the desired RBAC model, and automated procedures synchronize the account to match that model, detecting and correcting drift along the way.

---

## Architecture Overview

### Design Principles
1. **Declarative Configuration:** Admins define desired state in control tables; the system enforces it
2. **Automated Enforcement:** Stored procedures execute grants/revokes based on configuration
3. **Drift Detection:** Daily monitoring detects differences between intended and actual state
4. **Convention-Based:** Role naming patterns (`SC__`, `DB__`) enable automated role creation and discovery
5. **Scalable:** Handles 100s of databases and 1000s of roles with minimal overhead

### Core Components

**Database Roles** (Snowflake objects)
- Schema-level roles: `SC__[SCHEMA_NAME]__[ACCESS_LEVEL]`
  - Example: `SC__FINANCE__OWNER`, `SC__FINANCE__READER`
- Database-level roles: `DB__[DATABASE_NAME]__[ACCESS_LEVEL]`
  - Example: `DB__SALES__WRITER`, `DB__SALES__METADATA`

**Account Roles** (assigned to users)
- Global functional roles like ENGINEER, ANALYST, READER, METADATA
- Granted to database roles via inheritance

**Control Tables** (ACCOUNT_ADMIN.ACCESS_CONTROL schema)
- `MANAGED_DATABASES` - Which databases are under RBAC control
- `ACCESS_HIERARCHY` - How access levels inherit privileges
- `ACCESS_PRIVILEGES` - What permissions each level grants
- `ACCOUNT_ROLES` - Global account roles
- `ACCOUNT_ROLE_ACCESS` - Account role → database → schema → access level mappings
- `SENSITIVE_OBJECTS` - PII/protected data requiring strict monitoring

---

## Phase 1: Configuring Access (Setup & Definition)

### Step 1a: Define Managed Databases
**What:** Register which databases are managed by the RBAC system

**Control Table:** `MANAGED_DATABASES`

**Process:**
```
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.MANAGED_DATABASES 
  (DATABASE_NAME, IS_ACTIVE, OWNER_ROLE)
VALUES 
  ('SALES_DB', TRUE, 'DATA_PLATFORM_MANAGER'),
  ('FINANCE_DB', TRUE, 'DATA_PLATFORM_MANAGER'),
  ('CUSTOMER_360_DB', TRUE, 'DATA_PLATFORM_MANAGER');
```

**InterLock UI:**
- Click "RBAC System" → "Databases"
- Add/edit managed databases
- Toggle active status
- Assign owner roles
- View current database list

**Setup vs Migration:**
- **New:** Register all planned databases
- **Migration:** Register existing databases to bring under management

---

### Step 1b: Define Access Hierarchy
**What:** Establish inheritance relationships between access levels

**Control Table:** `ACCESS_HIERARCHY`

**Example Hierarchy:**
- `OWNER` can do everything the `WRITER` can do + ownership privileges
- `WRITER` can do everything the `READER` can do + write/insert/update/delete
- `READER` can do everything the `METADATA` can do + select data
- `METADATA` can only read object metadata (no data access)

**Process:**
```
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.ACCESS_HIERARCHY
  (SOURCE_LEVEL, TARGET_LEVEL, CHILD_LEVEL)
VALUES
  ('OWNER', 'WRITER', 'READER'),     -- OWNER inherits from WRITER
  ('WRITER', 'READER', 'METADATA'),  -- WRITER inherits from READER
  ('READER', 'METADATA', NULL);      -- METADATA is base level
```

**InterLock UI:**
- Click "RBAC System" → "Access Hierarchy"
- Visualize hierarchy tree/graph
- Add/edit inheritance relationships
- Detect circular dependencies (prevents misconfiguration)
- Validate before saving

**Setup vs Migration:**
- **New:** Define custom hierarchy (or use template)
- **Migration:** Import from existing role structure

---

### Step 1c: Define Access Privileges
**What:** Specify exactly what permissions each access level grants at each layer

**Control Table:** `ACCESS_PRIVILEGES`

**Layers:** DATABASE and SCHEMA

**Access Levels:** OWNER, WRITER, READER, METADATA

**Privilege Types:** DIRECT (on object itself) and CHILD (on child objects)

**Example Configuration:**
```
-- DATABASE level, OWNER access
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.ACCESS_PRIVILEGES
  (LAYER, ACCESS_LEVEL, PRIVILEGE_TYPE, PRIVILEGE, CHILD_OBJECT_TYPE)
VALUES
  ('DATABASE', 'OWNER', 'DIRECT', 'OWNERSHIP', NULL),
  ('DATABASE', 'OWNER', 'CHILD', 'CREATE SCHEMA', 'SCHEMA'),
  ('DATABASE', 'OWNER', 'CHILD', 'USAGE', 'SCHEMA'),
  
  -- DATABASE level, WRITER access
  ('DATABASE', 'WRITER', 'CHILD', 'CREATE SCHEMA', 'SCHEMA'),
  ('DATABASE', 'WRITER', 'CHILD', 'USAGE', 'SCHEMA'),
  
  -- SCHEMA level, OWNER access
  ('SCHEMA', 'OWNER', 'DIRECT', 'OWNERSHIP', NULL),
  ('SCHEMA', 'OWNER', 'CHILD', 'CREATE TABLE', 'TABLE'),
  ('SCHEMA', 'OWNER', 'CHILD', 'SELECT', 'TABLE'),
  
  -- SCHEMA level, READER access
  ('SCHEMA', 'READER', 'DIRECT', 'USAGE', NULL),
  ('SCHEMA', 'READER', 'CHILD', 'SELECT', 'TABLE');
```

**InterLock UI:**
- Click "RBAC System" → "Access Privileges"
- Table editor with column filtering
- Drag-and-drop to copy from templates
- Privilege picker with autocomplete
- Validation of object type combinations

**Templates Available:**
- Minimal (OWNER/READER only)
- Standard (OWNER/WRITER/READER/METADATA)
- Healthcare (OWNER/CLINICIAN/ANALYST/AUDITOR)
- Finance (OWNER/TRADER/ANALYST/CONTROLLER)

**Setup vs Migration:**
- **New:** Start with standard template, customize as needed
- **Migration:** Import from existing role permission patterns

---

### Step 1d: Define Account Roles
**What:** Create global account-level roles representing job functions

**Control Table:** `ACCOUNT_ROLES`

**Purpose:** These roles are assigned to users; they're then granted to database roles via inheritance

**Standard Account Roles:**
- `ENGINEER` - Full development access, can create/modify objects
- `ANALYST` - Read and analysis access, limited write
- `READER` - Read-only access to published data
- `METADATA` - Metadata-only access, cannot see data
- Custom: `CLINICAL_STAFF`, `FINANCE_MANAGER`, `AUDITOR`, etc.

**Process:**
```
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.ACCOUNT_ROLES
  (ACCOUNT_ROLE_NAME, ROLE_DESCRIPTION, FUNCTIONAL_AREA, IS_ACTIVE)
VALUES
  ('ENGINEER', 'Full development and object creation access', 'Data Platform', TRUE),
  ('ANALYST', 'Analysis and limited write access', 'Data Platform', TRUE),
  ('READER', 'Read-only access to published data', 'Data Platform', TRUE),
  ('AUDITOR', 'Metadata and audit log access', 'Compliance', TRUE);
```

**InterLock UI:**
- Click "RBAC System" → "Account Roles"
- Create new roles with description
- Assign functional area (helps organize)
- Set active/inactive status
- Bulk import from CSV

**Setup vs Migration:**
- **New:** Define roles based on organizational structure
- **Migration:** Import existing account roles

---

### Step 1e: Map Account Roles to Database Roles
**What:** Define which database roles each account role should be granted across databases

**Control Table:** `ACCOUNT_ROLE_ACCESS`

**Example:**
```
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.ACCOUNT_ROLE_ACCESS
  (ACCOUNT_ROLE_NAME, DATABASE_NAME, SCHEMA_NAME, ACCESS_LEVEL, OBJECT_TYPE)
VALUES
  ('ENGINEER', 'SALES_DB', 'TRANSFORMS', 'OWNER', 'SCHEMA'),
  ('ENGINEER', 'SALES_DB', 'RAW', 'WRITER', 'SCHEMA'),
  ('ANALYST', 'SALES_DB', 'TRANSFORMS', 'READER', 'SCHEMA'),
  ('ANALYST', 'SALES_DB', 'RAW', 'READER', 'SCHEMA'),
  ('READER', 'SALES_DB', 'PUBLISHED', 'READER', 'SCHEMA'),
  ('READER', 'FINANCE_DB', 'PUBLISHED', 'READER', 'SCHEMA');
```

**Interpretation:**
- ENGINEER in SALES_DB.TRANSFORMS gets granted `SC__TRANSFORMS__OWNER`
- ANALYST in SALES_DB gets granted both `SC__TRANSFORMS__READER` and `SC__RAW__READER`
- READER gets access to published schemas across multiple databases

**InterLock UI:**
- Click "RBAC System" → "Access Matrix"
- Interactive grid: Account Roles (rows) × Databases/Schemas (columns)
- Color-coded access levels
- Drag-and-drop to assign access
- Bulk upload from template
- Duplicate across similar databases
- Validation: prevents invalid level combinations

**Access Level Selection:**
- Database level: Only meaningful levels (usually just OWNER or USAGE)
- Schema level: Full range (OWNER, WRITER, READER, METADATA)

**Setup vs Migration:**
- **New:** Define based on job functions and data sensitivity
- **Migration:** Import from existing user-to-role mappings

---

### Step 1f: Identify Sensitive Objects
**What:** Mark tables/schemas requiring strict access monitoring

**Control Table:** `SENSITIVE_OBJECTS`

**Example:**
```
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.SENSITIVE_OBJECTS
  (DATABASE_NAME, SCHEMA_NAME, OBJECT_NAME, OBJECT_TYPE, SENSITIVITY, REASON)
VALUES
  ('CUSTOMER_360_DB', 'PATIENT', NULL, 'SCHEMA', 'PII', 'Contains identifiable patient data'),
  ('FINANCE_DB', 'ACCOUNTS', 'TRANSACTION_HISTORY', 'TABLE', 'PII', 'Contains account holder SSN'),
  ('SALES_DB', 'RAW', 'CUSTOMER_PII', 'TABLE', 'PII', 'Customer names, emails, phone numbers');
```

**InterLock UI:**
- Click "RBAC System" → "Sensitive Objects"
- Database/schema/table browser
- Mark as sensitive with reason
- Select sensitivity level (PII, PHI, Financial, etc.)
- Bulk import from data catalog
- Integration with data classification tools

**Usage in Monitoring:**
- RBAC monitoring reports who can access sensitive objects
- High-value alerts on access changes to sensitive data

---

## Phase 2: Deploying Access (Execution & Enforcement)

### Step 2a: Deploy Account Roles
**Procedure:** `ACCOUNT_ADMIN.ACCESS_CONTROL.DEPLOY_ACCOUNT_ROLES`

**What It Does:**
1. Creates account roles defined in `ACCOUNT_ROLES` table
2. Establishes role hierarchy (inheritance) based on `ACCESS_HIERARCHY`
3. Applies role inheritance grants (e.g., ENGINEER inherits from ANALYST)

**InterLock UI:**
- Click "RBAC System" → "Deploy"
- Select "Account Roles" component
- Preview mode: Shows what will be created/changed
- Dry-run option: Test without executing
- Execute button: Deploys to Snowflake
- Status dashboard: Shows execution progress

**Execution Time:** Seconds to minutes depending on role count

**Idempotent:** Safe to run multiple times; no duplicates created

---

### Step 2b: Deploy Database Roles & Privileges
**Procedure:** `ACCOUNT_ADMIN.ACCESS_CONTROL.SYNC_RBAC_MODEL`

**What It Does:**
1. Reads control tables (MANAGED_DATABASES, ACCESS_PRIVILEGES, ACCOUNT_ROLE_ACCESS)
2. Computes desired state for all database roles
3. Compares against current Snowflake state
4. Creates missing roles
5. Grants missing privileges
6. (Optional) Revokes stale grants if specified

**Two Modes:**

**Mode 1: DRY_RUN => TRUE**
- Shows what would change without executing
- Safe to preview impact
- Used for validation before production deployment

**Mode 2: DRY_RUN => FALSE**
- Actually executes the deployment
- Applies all grants and role creation
- Idempotent: safe to run repeatedly

**InterLock UI:**
- Click "RBAC System" → "Deploy"
- Select "Database Roles & Privileges" component
- Show impact summary:
  - Roles to create
  - Privileges to grant
  - Stale roles/privileges to revoke
- Toggle "Dry Run" for preview
- Execute button
- Live progress feedback
- Rollback option (if partial failure)

**Execution Time:** Seconds for small deployments, up to minutes for enterprise-scale (100s of databases)

**Evolution:** 
- v1 (retired): Brute-force approach, ran every hour, took hours
- v2 (deprecated): Diff-based, faster but complex
- v3 (current): Rewritten for speed and simplicity, completes in seconds

**Scheduled Deployment:**
- `TASK__SYNC_RBAC_MODEL` runs continuously (every 5-15 minutes, configurable)
- Automatically keeps Snowflake state in sync with control tables
- No manual deployment needed after initial setup

---

### Step 2c: Grant Account Roles to Users
**Procedure:** Manual via `GRANT ROLE ... TO USER ...`

**But Can Be Orchestrated in InterLock:**

**InterLock UI:**
- Click "User Management" → "Role Assignment"
- Search/select user
- Select account role(s) to grant
- Set expiration date (for contractors) or mark as permanent
- Request approval if required (dual-auth mode)
- Execute grant
- Email user with role assignment notification

**Process:**
1. User assignment stored in user management table
2. InterLock executes `GRANT ROLE [ACCOUNT_ROLE] TO USER [USER]`
3. User now inherits all database role access for that account role
4. Monitoring tracks the assignment
5. Automatic revocation at expiration date (if set)

---

## Phase 3: Checking Access (Verification & Testing)

### Step 3a: Real-Time Verification
**Procedure:** `ACCOUNT_ADMIN.ACCESS_CONTROL.CHECK_MISSING_DATABASE_ROLES`

**What It Does:**
- Issues real-time SHOW commands to get current Snowflake state
- Compares against control tables
- Identifies any gaps (roles missing, privileges not granted)
- Zero latency (unlike monitoring which has 3-hour latency)

**InterLock UI:**
- Click "RBAC System" → "Verify"
- Select "Real-Time Check"
- Run check against live account
- Shows immediate results:
  - Missing roles
  - Missing privileges
  - Stale roles
- Filter by database, schema, or role
- Remediation recommendations

**Execution Time:** 10-90 minutes depending on scale (issues SHOW commands for every role)

**Use Cases:**
- Verify deployment completed successfully
- Validate before granting access to users
- Troubleshoot access issues ("why can't this user access that table?")

---

### Step 3b: Dry-Run Deployment Preview
**Procedure:** `SYNC_RBAC_MODEL(DRY_RUN => TRUE)`

**What It Does:**
- Shows exactly what would be deployed without making changes
- Computes diffs between current and desired state
- Safe preview of impact

**InterLock UI:**
- Click "RBAC System" → "Deploy"
- Toggle "Preview (Dry Run)"
- Execute
- Displays full impact report:
  - Roles to create
  - Privileges to grant
  - Grants to revoke
  - Estimated SQL statements count
- Review before committing to actual deployment

---

## Phase 4: Handling Rogue Access & Cleanup

### Step 4a: Detect Drift
**Alert:** `ACCESS_CONTROL.RBAC__ALERT__DRIFT`

**What It Does:**
- Runs daily at 06:00 UTC (configurable)
- Executes drift detection procedure
- Compares intended vs actual RBAC state
- Identifies 9 categories of issues:
  1. Missing managed databases
  2. Missing schema-level roles
  3. Missing database-level roles
  4. Missing account-role grants
  5. Stale schema-level roles
  6. Stale database-level roles
  7. Stale account-role grants
  8. Convention bleed (managed-style roles in unmanaged DBs)
  9. Orphaned/invalid configuration

**Output:**
- Markdown digest sent via webhook (Slack/Teams/email)
- Each issue categorized with severity
- Historical log stored in `RBAC__ALERT_LOG`
- Actionable next steps provided

**InterLock UI:**
- Click "RBAC System" → "Monitoring" → "Drift Detection"
- View latest drift report
- Filter by issue type/severity
- Drill into specific issues
- View historical drift trends
- One-click remediation (if configured)

**Configuration Options:**
- Schedule (daily, weekly, custom cron)
- Exclude specific admin roles from stale-grant detection
- Section row limits (default 50)
- Notification channel customization
- Alert thresholds

---

### Step 4b: Revoke Stale Access
**Procedures:**
- `REVOKE_FUTURE_GRANTS` - Stop granting new privileges via roles
- `REVOKE_STALE_DATABASE_ROLES` - Remove roles no longer in use
- `REVOKE_STALE_GRANTS` - Remove grants not in control tables

**InterLock UI:**
- Click "RBAC System" → "Cleanup & Remediation"
- View stale items identified by drift detection
- Preview revoke operations
- Confirm revoking specific roles/grants
- Bulk revoke with confirmation
- Audit log of all revocations

**Process:**
1. Drift detection identifies stale items
2. Review findings in monitoring dashboard
3. Approve revocation in InterLock
4. Execute revoke procedure
5. Verify removal via real-time check

---

### Step 4c: Investigate Rogue Grants
**Views:**
- `RBAC__MANUAL_GRANT_LOG` - Every GRANT/REVOKE outside the sync process
- `RBAC__MANUAL_GRANT_SUMMARY` - Aggregated by user/executing role

**What It Shows:**
- Who executed the grant/revoke
- What was granted (or revoked)
- Who benefited (the target user)
- When it happened
- Full SQL statement

**InterLock UI:**
- Click "RBAC System" → "Monitoring" → "Manual Activity"
- Browse manual grant log
- Filter by user, role, date range
- Search SQL for specific patterns
- Flag suspicious activity
- Create compliance report for audit

**Process Whitelist:**
- Automatically generated from procedures in ACCESS_CONTROL
- Extensible: register additional legitimate processes
- Example: "If SYSADMIN runs GRANT, it's legitimate (data product teams)"

**Configuration:**
- Add roles/users to whitelist
- Adjust lookback window for reports
- Custom alert thresholds

---

## Adding Bespoke Roles (Non-Standard Business Exception Roles)

**Scenario:** You need a custom role that doesn't fit standard OWNER/WRITER/READER/METADATA

**Process:**

### Step 1: Register Bespoke Role
```sql
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.ACCOUNT_ROLES
  (ACCOUNT_ROLE_NAME, ROLE_DESCRIPTION, IS_BESPOKE, BUSINESS_OWNER, REVIEW_FREQUENCY_DAYS)
VALUES
  ('CLINICAL_DIRECTOR', 'Leadership role with full access to all patient data', TRUE, 'VP_CLINICAL', 90);
```

### Step 2: Define Custom Permissions
```sql
INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.CUSTOM_PRIVILEGES
  (BESPOKE_ROLE, DATABASE_NAME, SCHEMA_NAME, PRIVILEGE, ON_OBJECT_TYPE)
VALUES
  ('CLINICAL_DIRECTOR', 'PATIENT_DB', 'CLINICAL', 'OWNERSHIP', 'SCHEMA'),
  ('CLINICAL_DIRECTOR', 'PATIENT_DB', 'PERSONNEL', 'SELECT', 'TABLE');
```

### Step 3: Assign to Users
```sql
GRANT ROLE CLINICAL_DIRECTOR TO USER JANE_DOE;
```

### Step 4: Monitor for Compliance
- Quarterly review required (REVIEW_FREQUENCY_DAYS = 90)
- Business owner approval needed to extend
- Drift detection flags if permissions drift from definition
- Manual grant log tracks any changes to bespoke role

**InterLock UI:**
- Click "RBAC System" → "Bespoke Roles"
- Register new bespoke role with business owner
- Define custom permissions (if different from standard)
- Set review frequency
- Assign to users
- Quarterly review reminders sent to business owner
- Track against compliance calendar

---

## Multi-Trust (SAML/SSO) Integration

**Scenario:** Users are managed in external IdP (Azure AD, Okta), not Snowflake

**Process:**
1. External identities federated to Snowflake users via SAML
2. InterLock manages role grants to those federated users
3. Access determined by role assignments in control tables
4. Same RBAC system applies regardless of auth method

**InterLock UI:**
- User search includes federated identities
- Role assignment works transparently with federated users
- No difference in RBAC workflow

---

## Sector-Specific Configurations

### Healthcare
- Extra sensitivity level for PHI (Protected Health Information)
- Automatic PII detection on tables with patient identifiers
- Audit requirements for specific roles (e.g., Clinical Director)
- Bespoke role examples: CLINICAL_STAFF, CLINICIAN_ADMIN, PHI_AUDITOR
- Compliance: Tie drift detection to HIPAA requirements

### Finance
- Extra sensitivity levels for trading data, account numbers
- Segregation of duties enforcement (separate traders/approvers)
- Audit trail requirements
- Bespoke role examples: TRADER, APPROVER, CONTROLLER
- Compliance: SOD validation on every role assignment

### Manufacturing/Retail
- Factory/store-specific data access patterns
- Hierarchy-based access (store manager > regional > corporate)
- Sensitivity levels for inventory, pricing, customer
- Bespoke examples: FACILITY_MANAGER, REGIONAL_ANALYST
- Compliance: Supply chain data governance

---

## Migration from Existing Access Model

**Scenario:** You have existing grants scattered across the account; need to consolidate into this system

### Phase 1: Assess Current State
**InterLock:**
- Click "RBAC System" → "Migration" → "Assess"
- App scans account for:
  - Existing role grants
  - User role assignments
  - Database role patterns
  - Privilege patterns
- Generates report:
  - Existing roles identified
  - Privilege clustering (groups of similar access)
  - User count by access pattern
  - Recommendations for account role structure

### Phase 2: Import & Normalize
**InterLock:**
- Click "RBAC System" → "Migration" → "Import"
- Map existing roles to account roles (or create new)
- Map existing privileges to access levels
- Define databases to bring under management
- Preview resultant control table data

### Phase 3: Validate & Adjust
- Run dry-run of sync to see what would change
- Compare against current state
- Identify and fix conflicts
- Adjust control tables as needed

### Phase 4: Staged Rollout
- Enable RBAC management for 1-2 databases first
- Verify no disruption
- Gradually expand to more databases
- Keep old access model in parallel during transition

### Phase 5: Cleanup & Cutover
- After all databases transitioned
- Remove old role grants
- Run final drift detection
- Decommission old role management processes

---

## Best Practices

### Configuration
1. **Start with standard access levels** (OWNER/WRITER/READER/METADATA) before creating custom levels
2. **Use database tiers** (BRONZE/SILVER/GOLD) to create natural role separation
3. **Keep account roles functional** (ENGINEER, ANALYST, READER) not individual-user-based
4. **Document bespoke roles** thoroughly; require business owner approval
5. **Test privilege changes** in non-prod before deploying to production

### Operations
1. **Automate role assignment** through InterLock rather than manual GRANT statements
2. **Use dual-auth** for high-risk role modifications
3. **Monitor drift detection** alerts daily
4. **Review manual grant log** weekly to catch rogue access
5. **Run real-time checks** before granting access to new users
6. **Periodically audit** sensitive object access (monthly)

### Compliance
1. **Mark sensitive data** in control tables
2. **Set review frequency** for bespoke roles
3. **Keep audit logs** for compliance investigations
4. **Document access decisions** with business rationale
5. **Involve business owners** in role structure design

### Scaling
1. **Use materialized access matrices** for 100+ databases
2. **Implement database-level management** for very large organizations
3. **Use inheritance** to reduce privilege redundancy
4. **Partition control tables** by domain for team-based management
5. **Cache role definitions** if drift checks become slow

---

## Related Features

- **RBAC Monitoring:** Drift detection, review reports, manual activity tracking
- **User Management:** Integration with user creation and role assignment
- **Governance:** SoD rules enforcement across roles, RLS policies
- **Audit & Compliance:** Event logs, access trails, sensitive object tracking


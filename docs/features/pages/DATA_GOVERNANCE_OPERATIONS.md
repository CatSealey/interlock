# Data Governance & Operational Features

## Overview

Comprehensive features for data governance, warehouse management, data lake generation, and operational automation that complete the full data-platform governance stack (Snowflake as the reference platform).

---

## Data Lake Generation

### Purpose

Create a unified, centralized data layer providing consistent views across multiple source databases. Typically organized as BRONZE → SILVER → GOLD dimensional model.

### Architecture

**Source Databases:** Multiple operational/analytical databases
- RAW_DATABASE (various source systems)
- SALES_OPERATIONAL (transactional)
- FINANCE_OPERATIONAL (accounting)
- CUSTOMER_CRM (CRM data)

**Centralized Data Lake:**
- Single UNIFIED_DATA_LAKE database
- BRONZE schema: Raw copies of all source tables (minimal transformation)
- SILVER schema: Cleansed, conformed tables
- GOLD schema: Curated dimensional models for analytics

**Benefits:**
- Single source of truth
- Consistent naming/structure across org
- Governed access in one place
- Simplified analytics layer
- Metadata tracking of all views
- Automatic view refresh

### Configuration

**Step 1: Define Source Database Mappings**

**InterLock UI:**
- Click "Data Governance" → "Data Lake" → "Define Sources"
- Add source database:
  - Source database name (RAW_DATABASE)
  - Source schemas to include (RAW, STAGING)
  - Target schema in data lake (BRONZE)
  - Refresh frequency (daily, hourly)
  - Owner role (who manages this mapping)
- Add multiple sources as needed

**Example Configuration:**
```
Source: RAW_DATABASE.RAW_SALES_DATA
  → Target: UNIFIED_DATA_LAKE.BRONZE.V_SALES_RAW
  → Refresh: Daily at 2am
  → Owner: DATA_PLATFORM_TEAM

Source: FINANCE_DB.GL_DATA
  → Target: UNIFIED_DATA_LAKE.BRONZE.V_FINANCE_GL
  → Refresh: Daily at 3am
  → Owner: FINANCE_TEAM
```

**Step 2: Configure Transformations (SILVER Layer)**

For each Bronze view, define Silver transformation:
- Cleansing rules (null handling, data type conversions)
- Standard column naming (uppercase, no spaces)
- Surrogate key generation (e.g., CUSTOMER_ID)
- Deduplication rules
- Slowly Changing Dimension (SCD) type (if applicable)

**InterLock UI:**
- Click "Data Lake" → "Transformations"
- Select Bronze view to transform
- Define SQL transformation
- Template: Remove nulls, standardize names, add SCD tracking
- Test transformation on sample data
- Schedule execution

**Step 3: Create Dimensional Models (GOLD Layer)**

Curated tables optimized for analytics:
- Star schema (fact + dimension tables)
- Materialized views
- Data marts by business area

**InterLock UI:**
- Click "Data Lake" → "Dimensional Models"
- Create new model:
  - Model name (DIM_CUSTOMER, FACT_SALES)
  - Source tables (from SILVER)
  - Join conditions
  - Grain (one row per what?)
  - Metrics/dimensions
- InterLock generates SQL
- Test on sample data
- Schedule execution (nightly after Silver refresh)

**Example Dimensional Model:**
```
FACT_SALES (grain: one row per transaction)
  - TRANSACTION_ID (fact key)
  - CUSTOMER_ID (dimension key)
  - PRODUCT_ID (dimension key)
  - STORE_ID (dimension key)
  - DATE_ID (dimension key)
  - SALES_AMOUNT
  - QUANTITY
  - DISCOUNT

DIM_CUSTOMER
  - CUSTOMER_ID
  - CUSTOMER_NAME
  - ADDRESS
  - ACTIVE_FLAG
  - EFFECTIVE_DATE / END_DATE (SCD Type 2)
```

**Step 4: Automation & Scheduling**

InterLock creates scheduled tasks:
- TASK_BRONZE_REFRESH: Copy source tables to BRONZE (refreshes at specified time)
- TASK_SILVER_REFRESH: Run transformations (depends on BRONZE)
- TASK_GOLD_REFRESH: Create dimensional models (depends on SILVER)
- TASK_DATA_LAKE_SUMMARY: Generate metadata report

**Monitoring:**
- Click "Monitoring" → "Data Lake"
- View:
  - Last refresh time for each layer
  - Rows updated in each view
  - Refresh duration
  - Failed refreshes (alert)
  - Data freshness status

### Data Lake Metadata

**Metadata Tables Generated:**
- `DATA_LAKE_CATALOG`: All views/tables in data lake
  - Source database/schema
  - Target database/schema
  - Last refresh time
  - Row count
  - Data freshness (hours old)
  - Owner
  - Documentation link

**Example Query:**
```sql
SELECT *
FROM UNIFIED_DATA_LAKE.METADATA.DATA_LAKE_CATALOG
WHERE SCHEMA_NAME = 'GOLD'
ORDER BY LAST_REFRESH_TIME DESC;
```

### RBAC Integration

**Default Access:**
- BRONZE: ANALYST role (read-only)
- SILVER: ANALYST role (read-only)
- GOLD: ANALYST role, READER role (read-only)
- Metadata: Public read (everyone can view catalog)

**Customization:**
- Mark specific tables as sensitive (PATIENT_DATA, EMPLOYEE_PAYROLL)
- Sensitive tables restricted to specific roles
- RLS policies on dimensional models (if needed)

### New Setup vs Migration

**New Setup:**
1. Define source database mappings
2. InterLock auto-creates BRONZE views
3. Define SILVER transformations
4. Define GOLD dimensional models
5. Schedule and test
6. Announce to analytics team

**Migration:**
1. Assess existing data lake (if any)
2. Import existing view definitions
3. Validate transformations working
4. Adjust refresh schedules
5. Migrate users to new platform
6. Decommission old data lake (if applicable)

---

## Warehouse Management

### Warehouse Types & Templates

**Standard Warehouse: WH_ADMIN**
- Size: X-Small (1 credit/min)
- Auto-suspend: 120 seconds
- Max cluster size: 1
- Purpose: Admin queries, maintenance
- Assigned to: ADMIN roles

**Development Warehouse: WH_DEV**
- Size: Small (2 credits/min)
- Auto-suspend: 300 seconds
- Max cluster size: 3
- Purpose: Development, testing
- Assigned to: ENGINEER, DEVELOPER roles
- Cost: Moderate (development acceptable)

**Production Warehouse: WH_ANALYTICS**
- Size: Medium-Large (8-16 credits/min)
- Auto-suspend: None (always running)
- Max cluster size: 10
- Min cluster size: 1 (scale down in off-hours)
- Purpose: Analytics queries
- Assigned to: ANALYST, READER roles
- Cost: High (critical for business)

**ETL Warehouse: WH_ETL**
- Size: Large (16 credits/min)
- Auto-suspend: 60 seconds (finish fast, turn off)
- Max cluster size: 5
- Purpose: Data loads, transformations
- Assigned to: Data integration tools, engineers
- Cost: Controlled (only on-demand)

**BI Warehouse: WH_BI**
- Size: Medium (4 credits/min)
- Auto-suspend: None (Tableau always connected)
- Max cluster size: 5
- Purpose: Tableau, Power BI, dashboarding
- Assigned to: BI ROLE
- Cost: Moderate (constant background queries)

### Creating Custom Warehouses

**InterLock UI:**
- Click "Operations" → "Warehouses"
- Click "Create Warehouse"
- Define:
  - Name (follow naming convention: WH_*)
  - Size (X-Small to 4X-Large)
  - Auto-suspend time (seconds)
  - Max cluster size (1-10)
  - Statement timeout (seconds, default 24 hours)
  - Comment (purpose, owner contact)
- Assign roles:
  - Which roles can use this warehouse?
  - Read-only vs modify warehouse settings
- Save

**Security Considerations:**
- Restrict sensitive warehouse access (production, ETL) to limited roles
- SYSADMIN can always access any warehouse
- Grant specific roles usage on specific warehouses

### Warehouse Resource Monitor (Cost Control)

**Purpose:** Control credit consumption and cost

**Monitors Available:**
- MONITOR_PRODUCTION: Alert if >100 credits/day
- MONITOR_DEV: Alert if >50 credits/day
- MONITOR_ETL: Alert if >200 credits/week

**InterLock UI:**
- Click "Operations" → "Resource Monitors"
- View all monitors and their thresholds
- Configure:
  - Credit limit (hard cap or alert threshold?)
  - Notification action (email, Slack)
  - Who to notify
  - Time window (daily, weekly)

**Automatic Actions:**
- Alert: Send notification when threshold exceeded
- Suspend: Auto-suspend warehouse when limit reached
- Notify: Email admin with cost summary

### Warehouse Cost Analysis

**InterLock Report:**
- Click "Operations" → "Cost Analysis"
- View:
  - Credit consumption by warehouse (daily trending)
  - Credit consumption by role (which teams burning credits?)
  - Top expensive queries
  - Underutilized warehouses (candidate for shutdown)
  - Cost forecast (next month)

**Example Insights:**
- "WH_ANALYTICS using 1000 credits/day (75% of total spend)"
- "ANALYST role running inefficient queries (avg 50 credits/query)"
- "WH_DEV idle 60% of time - consider auto-suspend time reduction"

---

## Sensitive Data Management

### Data Classification

**Classification Levels:**
- PII (Personally Identifiable Information): Names, SSN, email, phone
- PHI (Protected Health Information): Patient IDs, diagnoses, medications (healthcare)
- Financial: Account numbers, salaries, trading data
- Confidential: Trade secrets, strategic data
- Public: Published data, no restriction

**InterLock UI:**
- Click "Data Governance" → "Sensitive Data"
- Browse all tables/columns
- Tag with classification level:
  - Click table → Select columns → Apply classification
  - Or bulk import classifications from data catalog
- Approval process for sensitive data (data owner approves)

### Sensitive Data Access Tracking

**Automatic Tracking:**
- Every query accessing sensitive data is logged
- User, query, table, columns accessed all recorded
- Timestamp and execution context captured

**InterLock Dashboard:**
- Click "Monitoring" → "Sensitive Data Access"
- View:
  - Who accessed what sensitive data
  - When (date/time)
  - Query details (what exactly did they query?)
  - Frequency trends
- Filter by:
  - User
  - Sensitive table
  - Time range
  - Classification level

**Alerts:**
- Unusual access pattern (user accessing data they don't normally)
- After-hours sensitive data access
- Bulk data extraction (downloading lots of rows)
- Cross-company access (user from different company accessing data)

### Data Masking (If Applicable)

**When:** Snowflake Dynamic Data Masking (DDM) feature used

**Purpose:** Anonymize sensitive columns for certain roles

**Example:**
- ANALYST sees: 555-##-####
- ADMIN sees: 555-12-1234
- Table: CUSTOMER.CUSTOMER_PII
- Masked column: SSN
- Mask function: Redact all but first 3 digits

**InterLock Masking Management:**
- Click "Data Governance" → "Data Masking"
- View all masking policies applied
- Create/modify masking:
  - Select table and column
  - Select masking function (replace, redact, regex)
  - Select which roles see unmasked
  - Test with different roles
- Apply to Snowflake

---

## Role & Access Management by Function

### Role Groupings

**Analytics Roles:**
- ANALYST: Read data, create views, run queries
- READER: Read published data only
- METADATA: Metadata access only

**Engineering Roles:**
- ENGINEER: Full development, can create tables/schemas
- DBT_ROLE: Used by dbt for transformations
- INFRASTRUCTURE: Warehouse/compute management

**Admin Roles:**
- SECURITYADMIN: Manage users, roles, authentication
- SYSADMIN: Own all objects, full control
- ACCOUNTADMIN: Account-level settings (few users)

**Functional Roles:**
- TABLEAU_CONNECTOR: BI tool access
- ETL_PROCESS: Data integration access
- MONITORING_ADMIN: Monitoring/alert management

### InterLock Role Dashboard

**Click "RBAC System" → "Roles"**
- View all roles in system
- Filter by type (functional, account, database)
- See:
  - Role owners
  - Number of users in role
  - Last review date
  - Permissions summary
  - Grant hierarchy
- Search for role
- View who's in each role
- See what each role can access

---

## Utilities & Templates

### General Snowflake Utilities

**Time Travel & Undrop**
- Quick procedure to restore dropped table: `UNDROP TABLE ...`
- Query historical data at point in time
- Recover deleted data (within 90 days)

**Cloning**
- Create full copy of database/schema/table
- Zero-copy cloning (uses snapshots)
- Useful for: Testing, backups, dev environments

**Data Generation**
- Generate test data (DIM_DATE, DIM_TIME)
- Generate sequences for IDs
- Load test data for development

**PUT/GET**
- Upload files to stage for testing
- Download query results
- File transfer utilities

### Custom Utilities

**InterLock Custom Code:**
- Click "Utilities" → "Templates"
- Available templates:
  - Stored procedures (common patterns)
  - User-defined functions (SQL, Python)
  - Data generation scripts
  - Bulk operations
  - Metadata extraction
  - Cost reporting

**Creating Custom Utilities:**
- Click "Create Custom Utility"
- Write SQL/Python
- Save as stored procedure or function
- Add to library for reuse
- Test before production use

---

## Audit & Compliance Reporting

### Pre-Built Reports

**Access Reports:**
- User access matrix (who has access to what)
- Role assignments by user
- Role changes (history)
- User lifecycle (onboarded/offboarded)

**Governance Reports:**
- RBAC drift detection
- SoD violation summary
- Sensitive data access audit
- Policy violation incidents

**Operational Reports:**
- Warehouse credit usage
- Query performance
- Data load success rates
- System uptime/availability

**Compliance Reports:**
- HIPAA compliance (healthcare)
- SOX compliance (finance)
- GDPR compliance (privacy)
- Custom compliance mappings

**InterLock UI:**
- Click "Reporting & Compliance"
- Pre-built reports listed by category
- Run report (select date range, parameters)
- View in-dashboard or download (PDF, Excel, CSV)
- Schedule recurring report delivery (email)

### Custom Reports

**Build Custom Report:**
- Click "Reports" → "Create Custom Report"
- Query builder or SQL editor
- Select:
  - Data source (tables/views)
  - Time range
  - Filters
  - Formatting
- Test report
- Save for reuse
- Schedule delivery

### Compliance Calendar

**InterLock Compliance Calendar:**
- Click "Compliance"
- View scheduled activities:
  - Monthly access reviews (1st Friday)
  - Quarterly security reviews (end of quarter)
  - Annual compliance audit (April)
  - Credential rotation schedule
  - Policy review dates
  - Training due dates
- Color-coded by status (pending, in-progress, completed)
- Automatic reminders 1 week before

---

## Change Management Integration

### Change Requests

**When Change Needed:**
- Add new database
- Modify access model
- Change authentication policy
- Deploy new monitoring
- Update sensitive data list

**InterLock Change Request Workflow:**
1. Click "Operations" → "Change Requests"
2. Create new request:
   - Type (New database, RBAC change, etc.)
   - Description
   - Business justification
   - Proposed changes (in detail)
   - Timeline (when needed)
3. Submit for approval:
   - Auto-routes to appropriate approver
   - Requires Security approval
   - May require DBA approval
   - May require Business owner approval
4. Review period (typically 5 business days)
5. Approval or request for changes
6. Implementation (by assigned owner)
7. Verification (confirm change successful)
8. Close request

**Change History:**
- Click "Audit" → "Change History"
- View all changes made
- Filter by date, type, approver
- Trace decisions and approvals

---

## Integration with dbt

### dbt Project Integration

**Scenario:** Using dbt for transformations in Snowflake

**InterLock dbt Features:**
- Click "External Access" → "dbt Integration"
- Register dbt Cloud project:
  - Project name
  - dbt Cloud URL
  - API token
  - Snowflake warehouse to use
- Automatic linking:
  - dbt models → Snowflake views/tables
  - dbt tests → Snowflake quality checks
  - dbt documentation → InterLock data catalog

**Monitoring dbt Runs:**
- Click "Monitoring" → "dbt Runs"
- View:
  - Last dbt run status
  - Models run
  - Tests executed
  - Test failures
  - Execution time
  - Credit usage
- Alerts on:
  - dbt run failures
  - Test failures
  - Long-running models

**dbt Role Management:**
- Service principal created for dbt
- Automatic role assignment (DEVELOPER role in DEV, etc.)
- Credentials managed in InterLock
- Credential rotation tracked

---

## Disaster Recovery & Backup

### Account Backup Strategy

**Backup Scope:**
- Database definitions (schema, objects)
- Data (full or incremental)
- Security config (roles, grants, policies)
- User configuration
- Monitoring setup

**InterLock Backup Features:**
- Click "Operations" → "Backup & Recovery"
- Automated daily backup:
  - Configuration backup (every 6 hours)
  - Data backup (nightly)
  - Retention (30 days for config, 90 days for data)
- Manual backup:
  - On-demand backup before major change
  - Full or selective backup
  - Can export to external storage

**Recovery Options:**
- Restore entire database
- Restore specific schema
- Restore specific table (via time travel, if available)
- Restore security config (roles, grants)

**Disaster Recovery Plan:**
- Click "Compliance" → "Disaster Recovery Plan"
- Review documented plan:
  - RTO (Recovery Time Objective): 4 hours
  - RPO (Recovery Point Objective): 1 hour
  - Backup strategy
  - Testing schedule
  - Escalation process
- Track DR testing (quarterly)

---

## Related Features

- **RBAC System:** Defines who can access warehouses/data
- **Monitoring:** Tracks warehouse usage and data access
- **User Management:** Manages warehouse access assignments
- **External Access:** Integrations (dbt, Matillion) use warehouses and access data


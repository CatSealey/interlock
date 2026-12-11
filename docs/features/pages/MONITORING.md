# Monitoring & Observability Features

## Overview

Comprehensive monitoring capabilities providing automated detection, alerting, and manual investigation across all critical data-platform infrastructure components (Snowflake is the reference platform). The app supports both new deployments and migration of existing environments, with zero or minimal manual oversight required.

## Core Monitoring Pillars

### 1. Alert Monitoring
**Purpose:** Monitor Snowflake alert objects for failures and execution issues

**Functionality:**
- Automated tracking of all alert objects in the account
- Real-time failure detection and categorization
- Integration with notification systems (Slack, Teams, email)
- Historical alert execution patterns and trends
- Alert performance metrics (execution time, success rates)

**Setup Mode:**
- **New Setup:** Create monitoring alerts from scratch
- **Migration:** Ingest and monitor existing alert objects

**Automation Level:** Fully automated - scheduled checks, webhook notifications

**Key Capabilities:**
- Monitor alert trigger conditions and thresholds
- Track alert action execution success/failure
- Identify misconfigured alerts
- Historical execution trending
- Alert dependency visualization

**Dependencies:**
- Snowflake alert objects must exist
- (Optional) Slack/Teams webhook for notifications
- (Optional) Email integration for digest reports

---

### 2. Task Monitoring
**Purpose:** Track Snowflake scheduled task execution, performance, and failures

**Functionality:**
- Monitor all task objects and their execution history
- Detect task failures and execution anomalies
- Track task performance metrics (duration, warehouse credits)
- Identify long-running or resource-intensive tasks
- Task dependency chain monitoring
- Credit consumption trending by task

**Setup Mode:**
- **New Setup:** Deploy task monitoring from scratch
- **Migration:** Monitor existing task ecosystem

**Automation Level:** Fully automated - hourly/daily checks, alert on anomalies

**Key Metrics Tracked:**
- Task execution status (success/failed/timeout)
- Execution duration (actual vs expected)
- Warehouse credit consumption per task
- Task concurrency tracking
- Error messages and root causes
- Task scheduling accuracy (did it run on time?)

**Deployment Components:**
- Task monitoring schema and tables
- Core object tracking tables
- Alert detection procedures
- Failure root-cause analysis queries
- Performance trending views

**Dependencies:**
- Active Snowflake tasks
- Warehouse allocation for monitoring queries
- (Optional) Notification integration

---

### 3. RBAC Monitoring (Role-Based Access Control)
**Purpose:** Detect drift in RBAC model, track unauthorized grants, report access patterns

**This is the most comprehensive monitoring module with three complementary capabilities:**

#### 3.1 Drift Detection
**What it does:** Daily automated check comparing the intended RBAC model (defined in control tables) against actual Snowflake state

**Detects:**
1. Missing managed databases (database exists but not registered)
2. Missing schema-level roles (`SC__*` pattern)
3. Missing database-level roles (`DB__*` pattern)
4. Missing account-role → database-role grants
5. Stale roles (from deleted schemas/databases still active)
6. Convention bleed (managed-style roles in unmanaged databases)
7. Orphaned config (control table rows with non-existent targets)
8. Missing role-hierarchy grants (inheritance relationships broken)
9. Invalid access levels (unsupported configurations)

**Output:** 
- Markdown digest via webhook (Slack/Teams/email)
- Persistent storage in `RBAC__ALERT_LOG` for historical analysis
- Per-section summaries with configurable row limits

**Configuration Options:**
- Exclude specific admin roles from stale-grant detection
- Customize max rows per section (default 50, capped excess in summary)
- Different thresholds for different drift categories
- Sandpit database exclusion (intentionally unmanaged databases)

**Latency:** Uses ACCOUNT_USAGE (3-hour acceptable latency); real-time checks via procedures available

#### 3.2 Periodic Review Reporting
**What it does:** Weekly (or monthly) summary of who can access what, with sensitive data focus

**Reports Include:**
- Summary tables of access by role
- Detailed role-to-object mapping
- Sensitive object access (who can see your PII/protected data)
- Manual RBAC activity (unauthorized grants/revokes)
- Role blast-radius analysis (widest access)
- User-to-access-path traceability

**Key Queries Provided:**
- "What can role X access?"
- "Who can access sensitive table Y?"
- "Which roles have widest blast radius?"
- "What manual RBAC changes in last 7 days?"
- "Unresolved drift in last 30 days?"

**Configuration:**
- Weekly (Monday 08:00 UTC) or monthly (1st of month, 08:00 UTC)
- Configurable lookback window for manual activity (default 7 days)
- Max roles per object for digest readability (default 10)
- Markdown formatting for email/webhook delivery

#### 3.3 Manual Activity Tracking
**What it does:** Surfaceall GRANT/REVOKE statements executed outside the centralized RBAC sync process

**Identifies:**
- Who executed the grant/revoke
- What was granted/revoked
- Which user benefited
- When it happened
- Full SQL statement executed

**Use Cases:**
- Spot ad-hoc access grants bypassing the system
- Identify users making unauthorized access changes
- Audit trail for compliance investigations
- Distinguish legitimate delegation vs rogue changes

**Process Whitelist:**
- Automatically derived from procedures in `ACCOUNT_ADMIN.ACCESS_CONTROL`
- Extensible: can register additional legitimate processes
- Includes `SYSTEM` role by default

**Configuration:**
- Add additional roles to whitelist (e.g., if data product teams use SYSADMIN)
- Adjust lookback window for summary reports
- Custom thresholds for flagging suspicious activity

**RBAC Monitoring Prerequisites:**
- Access to `ACCOUNT_ADMIN.ACCESS_CONTROL.*` tables (MANAGED_DATABASES, ACCESS_HIERARCHY, ACCOUNT_ROLES, ACCOUNT_ROLE_ACCESS, SENSITIVE_OBJECTS)
- `IMPORTED PRIVILEGES` on SNOWFLAKE database
- Database-role naming convention: `SC__[SCHEMA]__[LEVEL]` and `DB__[DATABASE]__[LEVEL]`
- Sensitive objects table for tracking PII/restricted data

---

### 4. Ingestion Monitoring
**Purpose:** Monitor data loads via COPY and Snowpipe, track errors and credit consumption

**Functionality:**
- Monitor COPY command execution history
- Snowpipe load tracking and error detection
- File-level load success/failure tracking
- Error message categorization and troubleshooting
- Credit consumption metrics
- Load throughput (bytes/files per time period)

**Setup Mode:**
- **New Setup:** Deploy monitoring from scratch
- **Migration:** Monitor existing copy/snowpipe operations

**Automation Level:** Fully automated - hourly error checks, daily threshold checks

**Monitoring Components:**

#### Copy/File Load Monitoring:
- Individual file load success/failure
- Error parsing and root-cause categorization
- Load file lineage (source → stage → table)
- Historical load trending
- Hourly failure alerts (if configured)
- Error type categorization (schema mismatch, data type, etc.)

#### Snowpipe Monitoring:
- Pipe execution status tracking
- Credit consumption per pipe
- Daily thresholds (default 10 credits = alert)
- Pipe performance trending
- Notification schedule (daily or custom)

**Key Metrics:**
- Files processed/failed
- Bytes ingested
- Load duration
- Credit consumption
- Error frequency and types
- Load success rate percentage

**Deployment Components:**
- Ingestion monitoring schema
- Core objects (tables/views)
- Alert detection procedures
- Error categorization logic
- Performance trending views

**Configuration:**
- Alert thresholds (failure count, credit limit)
- Lookback windows (default 3 hours for errors, 1 day for pipes)
- Notification schedules
- Integration with external systems

**Dependencies:**
- Active COPY operations or Snowpipe objects
- (Optional) Notification integration for alerts

---

### 5. Trust Center Monitoring
**Purpose:** Monitor account-level security configurations and compliance status

**Functionality:**
- Track Snowflake security features and their configuration
- Monitor Trust Center settings and status
- Account security posture scoring
- Compliance setting tracking
- Security feature enablement/configuration changes
- Account-wide security baseline enforcement

**Setup Mode:**
- **New Setup:** Establish security baseline monitoring
- **Migration:** Monitor existing security configuration

**Automation Level:** Fully automated - scheduled checks

**Key Areas Monitored:**
- Network policies and rules configuration
- Authentication policies enforcement
- Data governance features
- Encryption settings
- Account parameters related to security
- Feature availability in account

**Deployment Components:**
- Trust Center monitoring schema
- Security baseline tracking tables
- Compliance state views
- Security feature inventory
- Configuration change alerts

---

### 6. Access History Monitoring
**Purpose:** Investigate user login patterns, access history, and authentication events

**Functionality:**
- Query login history for users
- Track authentication methods used
- Identify failed login attempts
- Analyze access patterns (time, frequency, source)
- Detect unusual access behavior
- Multi-workspace access tracking

**Setup Mode:**
- **New Setup:** Deploy access history investigation queries
- **Migration:** Monitor existing access patterns

**Automation Level:** Semi-automated - manual investigation queries, optional scheduled summary reports

**Key Investigation Queries Provided:**
- "When did user X last login?"
- "Who logged in in the last 24 hours?"
- "Failed login attempts by user"
- "Access patterns by user/role/warehouse"
- "Unusual access times or sources"

**Data Sources:**
- SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
- SNOWFLAKE.ACCOUNT_USAGE.SESSIONS
- Associated query history for context

---

### 7. Login History Monitoring
**Purpose:** Aggregate and alert on authentication and login events

**Functionality:**
- Track successful and failed login attempts
- Identify authentication patterns
- Detect brute force attempts
- Monitor multi-factor authentication usage
- Alert on suspicious authentication patterns
- Geographic/IP-based access patterns (if available)

**Setup Mode:**
- **New Setup:** Deploy login monitoring
- **Migration:** Monitor existing authentication events

**Automation Level:** Fully automated - scheduled checks, real-time alerts on suspicious patterns

**Key Metrics:**
- Failed login rate
- MFA usage compliance
- First-time login detection
- Simultaneous session tracking
- Account lockout detection

---

## Implementation Paths in InterLock App

### Path 1: New Snowflake Environment
1. **Initial Setup**
   - Select monitoring modules to enable
   - Configure notification integrations (Slack/Teams/email)
   - Set alert thresholds and schedules

2. **Automated Deployment**
   - App creates all monitoring schemas and tables
   - Deploys stored procedures and alerts
   - Configures scheduled tasks
   - Tests connectivity and permissions

3. **Baseline Establishment**
   - Collect initial metrics for each module
   - Establish performance baselines
   - Configure sensitive object list (for RBAC module)

4. **Ongoing Operation**
   - Automated alerts on anomalies
   - Weekly/daily digest reports
   - Manual investigation queries available

### Path 2: Existing Snowflake Environment (Migration)
1. **Assess Current State**
   - Scan for existing monitoring infrastructure
   - Identify monitoring gaps
   - Detect existing alert/task configurations

2. **Merge & Augment**
   - Preserve existing monitoring where possible
   - Add missing modules incrementally
   - Consolidate duplicate monitoring

3. **Migrate Thresholds & Rules**
   - Import existing alert thresholds
   - Migrate notification configurations
   - Preserve alert history if available

4. **Gradual Rollout**
   - Enable modules one at a time
   - Validate against existing operations
   - Adjust thresholds based on observed patterns

---

## Notification Integrations

All monitoring modules support multiple notification channels:

- **Slack:** Direct channel messages, customizable formatting
- **Microsoft Teams:** Webhook notifications, rich formatting
- **Email:** Digest reports, HTML formatting
- **Webhooks:** Generic webhook for custom integrations
- **In-App:** Dashboard notifications and alerts

---

## Configuration & Customization

### Alert Thresholds
Each monitoring module allows customization of alert triggers:
- Failure rate percentages
- Credit consumption limits
- Count thresholds
- Time-based windows

### Schedules
- Task monitoring: Hourly checks (customizable)
- Alert monitoring: Real-time + hourly summary
- RBAC drift: Daily 06:00 UTC (customizable)
- RBAC review: Weekly Monday 08:00 or monthly 1st at 08:00
- Ingestion: Hourly errors, daily pipe credits
- Trust Center: Daily checks
- Access History: On-demand queries

### Report Formats
- Markdown for email/webhook
- SQL views for interactive querying
- Dashboard visualizations in InterLock
- CSV export for external analysis

---

## Security & Compliance

### RBAC for Monitoring
- Read-only access to monitoring views for ANALYST roles
- Full management of monitoring config for ADMIN roles
- Audit log of all monitoring configuration changes
- No modification of monitoring log data by standard users

### Data Retention
- Monitoring logs retained per Snowflake retention policies
- Sensitive object access logs retained separately
- Manual grant log maintained for compliance audit trail
- Historical trending available for 1-2 years

### Latency Considerations
- Real-time checks: SHOW commands (zero latency, slower execution)
- ACCOUNT_USAGE based: ~3-hour latency (acceptable for periodic monitoring)
- Manual query investigation: Sub-second for smaller time windows

---

## Related Features

- **RBAC System:** Monitoring supports the standardized RBAC model
- **Governance & Compliance:** Integration with SOD and RLS governance
- **User Management:** User access patterns tracked via monitoring
- **External Access:** Monitor external integration success/failure


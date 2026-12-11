# External Access & Integrations

## Overview

Framework for securely configuring outbound access from Snowflake to external systems, including notification systems (Slack, Teams), BI platforms (Tableau), data orchestration tools (dbt, Matillion), and cloud services. InterLock orchestrates secure credential management and provides templates for common integrations.

---

## External Access Foundation

### Security Architecture

**Network Rules** (Whitelist approach)
- Define allowed external endpoints (DNS names, IP ranges, domains)
- Prevent accidental access to unapproved systems
- Can be grouped by purpose (notifications, integrations, services)

**External Access Integrations** (Snowflake object)
- Reference network rules
- Bind specific external endpoints
- Store credentials securely
- Grant USAGE privilege to roles

**Calling Procedures** (Stored procedures & functions)
- Use external access to make outbound calls
- Encapsulate API logic
- Handle responses
- Manage error cases

**Credential Management**
- Stored in encrypted secrets
- Rotated automatically (where supported)
- Audit logged for all credential usage
- Never exposed in procedure logs

---

## Network Rules Configuration

### Defining Rules

**Purpose:** Create reusable lists of allowed external systems

**Rule Categories:**

**1. Internal Systems**
- Internal APIs (internal APIs, custom services)
- On-premises databases (external database servers)
- CIDR ranges for internal networks

**2. Cloud Services**
- Microsoft Azure services
- AWS services
- Google Cloud services
- Specific cloud endpoints

**3. Notification Platforms**
- Slack webhook endpoints
- Microsoft Teams webhook endpoints
- Email gateways
- Custom webhook receivers

**4. Data Integration Platforms**
- dbt Cloud endpoints
- Matillion DPC/ETL
- Fivetran
- Stitch

**5. BI Platforms**
- Tableau Cloud
- Power BI
- Looker
- Sisense

**6. Partner/Customer Access**
- Partner API endpoints
- Customer data platforms
- Third-party enrichment services

**7. Secure File Access**
- URL download endpoints (with gzip support)
- Content delivery networks
- External file servers

**InterLock UI:**
- Click "External Access" → "Network Rules"
- Create new rule
- Select rule type (category)
- Define endpoints:
  - DNS names (api.slack.com, webhook.example.com)
  - IP CIDR blocks (203.0.113.0/24)
  - Domains with wildcards (*.slack.com)
- Optional: Assign rule to process (Slack notifications, dbt sync, etc.)
- Test connectivity to endpoints
- Save rule for reuse

**Example Network Rules:**
```
Rule: SLACK_WEBHOOKS
Endpoints:
  - hooks.slack.com
  - api.slack.com

Rule: TEAMS_WEBHOOKS
Endpoints:
  - outlook.webhook.office.com

Rule: DBT_CLOUD
Endpoints:
  - cloud.getdbt.com
  - api.cloud.getdbt.com

Rule: AZURE_SERVICES
Endpoints:
  - *.azure.com
  - *.microsoft.com
  - *.windows.net
```

---

## Integration Templates & Setup

### 1. Slack Notifications

**Purpose:** Send alerts and reports to Slack channels

**Capabilities:**
- Real-time alerts (task failures, access changes)
- Daily/weekly digest reports (monitoring, RBAC drift)
- Custom channel routing (ops team, security team, etc.)
- Rich formatting (tables, code blocks, links)

**Setup Process:**

**Step 1: Create Slack App**
- Go to api.slack.com → Create New App
- Choose workspace
- Configure OAuth scopes: `chat:write`, `channels:read`
- Generate bot token
- Customize app icon and name

**Step 2: Add to Channel**
- In Slack workspace, create channel for Snowflake alerts
- Invite bot to channel (or use webhook)
- Note channel ID or webhook URL

**Step 3: InterLock Configuration**
- Click "External Access" → "Integrations" → "Slack"
- Select setup method:
  - Option A: Webhook URL (simpler, less flexible)
  - Option B: Bot token + channel mapping (more flexible)
- Enter Slack workspace name
- Enter bot token (if method B) or webhook URL (if method A)
- Test connectivity
- Configure alert routing:
  - Task monitoring → #ops-alerts
  - RBAC drift → #security-alerts
  - Ingestion errors → #data-team
- Save integration

**Step 4: Enable Alert Channels**
- Click each monitoring module that should use Slack
- Enable "Send to Slack"
- Select channel routing
- Configure formatting options
- Save

**Templates Provided:**
- Task failure alert format
- RBAC drift alert format
- Ingestion error alert format
- Custom table formatting

**Example Alert Messages:**
```
🚨 RBAC Drift Detected (2024-06-05 06:00 UTC)

Summary:
  Missing Schema Roles: 3
  Missing Grants: 7
  Stale Roles: 2
  
Details:
  Missing Roles:
    - SC__FINANCE__OWNER
    - SC__SALES__READER
    - SC__HR__WRITER
  
⚡ Next Action: Review and remediate
👉 Link: [View in InterLock](https://interlock.company.com/rbac/drift)
```

---

### 2. Microsoft Teams Notifications

**Purpose:** Similar to Slack but for Teams-based organizations

**Capabilities:**
- Webhooks to Teams channels
- Customizable card formatting
- Thread replies for follow-ups
- Custom channel routing

**Setup Process:**

**Step 1: Create Teams Webhook**
- Go to Teams channel
- Click "..." → Connectors → Configure "Incoming Webhook"
- Name the webhook (e.g., "Snowflake Alerts")
- Generate URL

**Step 2: InterLock Configuration**
- Click "External Access" → "Integrations" → "Teams"
- Enter webhook URL
- Configure channel routing
- Test message
- Save integration

**Configuration Same As Slack**
- Alert routing by module
- Formatting options
- Test connectivity

---

### 3. Email Digest Reports

**Purpose:** Send scheduled digests and alerts via email

**Capabilities:**
- Scheduled reports (daily/weekly/monthly)
- Alert notifications
- HTML formatting
- Attachment support (PDF reports, CSV exports)

**Email Recipients:**
- Functional distribution lists (ops@company, security@company)
- Specific user groups
- Multiple recipients per alert type

**Setup Process:**

**Step 1: Configure Email Integration**
- Click "External Access" → "Integrations" → "Email"
- Choose method:
  - Option A: Snowflake-native email (native capability, not external)
  - Option B: External SMTP server
  - Option C: Azure/Office 365 SMTP
  - Option D: External email service (SendGrid, Mailgun)

**Step 2: Configure SMTP (if option B/C/D)**
- SMTP server: mail.company.com (or cloud provider)
- Port: 587 (TLS) or 465 (SSL)
- Username/password (or OAuth token)
- From address: alerts@company.snowflake.local
- TLS/SSL options

**Step 3: Test Email**
- Send test message to admin
- Verify delivery
- Confirm formatting

**Step 4: Configure Scheduled Reports**
- Click each monitoring module
- Enable "Email digest"
- Select recipients (distribution lists)
- Set schedule (daily, weekly, specific times)
- Configure content:
  - What to include (summary, details, recommendations)
  - Format (HTML, plain text)
  - Attachments (CSV export, PDF, charts)
- Save

**Example Email Report:**
```
Subject: Snowflake Monitoring Summary - 2024-06-05

Daily Monitoring Report

Task Monitoring
  Total Tasks: 142
  Successful: 140 (98.6%)
  Failed: 2
    - TASK_LOAD_DAILY_SALES (failed at 2024-06-05 02:34)
    - TASK_COMPLIANCE_CHECK (timeout after 45 min)

RBAC Drift Detection
  Status: No drift detected ✓
  Roles verified: 340
  Privileges verified: 2,847

Ingestion Monitoring
  Load success rate: 99.2%
  Total bytes ingested: 2.4 TB
  Credit consumption: 847 credits

Sensitive Object Access
  CUSTOMER_PII accessed by: 3 users (normal)
  EMPLOYEE_PAYROLL accessed by: 1 user (expected)

---
View full report: https://interlock/monitoring/summary
```

---

### 4. dbt Cloud Integration

**Purpose:** Trigger dbt runs from Snowflake, manage dbt access to Snowflake

**Capabilities:**
- Execute dbt runs via Snowflake procedure
- Trigger dbt on task completion
- Monitor dbt run status in Snowflake
- Pass parameters from Snowflake to dbt

**dbt Cloud → Snowflake Access:**
1. Service principal created for dbt
2. Granted DEVELOPER role in DEV database, ANALYST in PROD
3. Key pair authentication (90-day rotation)

**Snowflake → dbt Cloud Access:**
1. dbt Cloud API token stored securely
2. Procedure calls dbt API to trigger runs
3. Monitor status in dbt UI

**Setup Process:**

**Step 1: Create dbt Service Principal**
- Click "User Management" → "Create User"
- Select "Service Principal (Key Pair)"
- Name: "dbt_cloud_automation"
- Generate key pair
- Download private key
- Note fingerprint

**Step 2: Assign Snowflake Permissions**
- Assign DEVELOPER role in DEV database
- Assign ANALYST role in PROD database
- Restrict to warehouse: WH_DBT

**Step 3: Obtain dbt API Token**
- Log into dbt Cloud
- Go to Account Settings → API Tokens
- Create new token for Snowflake integration
- Copy token (shown once)

**Step 4: InterLock Configuration**
- Click "External Access" → "Integrations" → "dbt Cloud"
- Enter dbt account ID (from dbt Cloud)
- Enter dbt API token
- Enter dbt project IDs to manage
- Select Snowflake service principal (dbt_cloud_automation)
- Test connectivity

**Step 5: Configure Automation**
- Optional: Create Snowflake task to trigger dbt runs
- Set schedule (e.g., daily at 6am)
- Configure parameters to pass to dbt (if needed)
- Monitor dbt runs from InterLock

**Example Workflow:**
```
Snowflake Task: LOAD_DAILY_DATA (runs at 1am)
  → Loads raw data into BRONZE schema
  → On success, triggers dbt run
  
dbt Cloud:
  → Executes dbt models
  → Transforms BRONZE to SILVER/GOLD
  → Runs data tests
  
InterLock Monitor:
  → Shows dbt run status
  → Alerts on dbt test failures
  → Tracks dbt execution time
```

---

### 5. Tableau Integration

**Purpose:** Grant Tableau access to Snowflake data

**Capabilities:**
- Create Tableau data sources connected to Snowflake
- Manage Tableau server connections
- Monitor Tableau → Snowflake access
- Rotate Tableau credentials

**Setup Process:**

**Step 1: Create Tableau Service Principal**
- Click "User Management" → "Create User"
- Select "Service Principal (PAT)"
- Name: "tableau_connector"
- Select token lifetime: 1 year (long for BI tools)
- Copy token for Tableau

**Step 2: Assign Snowflake Permissions**
- Assign ANALYST role (or custom BI role)
- Grant access to published schemas (e.g., PUBLISHED, ANALYTICS)
- Restrict warehouse to dedicated BI warehouse: WH_BI

**Step 3: Tableau Configuration (in Tableau)**
- Create new database connection to Snowflake
- Connection details:
  - Server: company.us-east-1.snowflakecomputing.com
  - Database: ANALYTICS_DB
  - Authentication: Username + password (PAT token)
  - Username: tableau_connector
  - Password: [PAT token from step 1]
- Name connection "Snowflake_Production"
- Test connection

**Step 4: Create Data Sources in Tableau**
- New data source → Select Snowflake connection
- Browse tables in published schemas
- Create data source with row-level security (if applicable)
- Publish to Tableau server

**Step 5: InterLock Monitoring**
- InterLock automatically discovers Tableau connection
- Monitors last successful connection time
- Alerts if connection fails repeatedly
- Monitors Tableau query performance
- Tracks warehouse credit usage from Tableau queries

**Credential Rotation:**
- When Tableau PAT expires (1 year)
- InterLock alerts 30 days before
- Generate new PAT
- Update in Tableau connection
- Old token disabled

---

### 6. Matillion DPC / ETL

**Purpose:** Configure data integration platform access to Snowflake

**Capabilities:**
- Matillion jobs read/write Snowflake data
- Manage Matillion service credentials
- Monitor Matillion → Snowflake data flows
- Secure credential storage

**Setup Process:**

**Step 1: Create Matillion Service Principal**
- Click "User Management" → "Create User"
- Select "Service Principal (Key Pair)"
- Name: "matillion_etl"
- Generate key pair
- Download private key

**Step 2: Assign Snowflake Permissions**
- Matillion typically needs:
  - WRITER role in RAW/STAGING databases
  - READER role in published databases
- Restrict to dedicated ETL warehouse: WH_ETL

**Step 3: Matillion Configuration (in Matillion)**
- Create new Snowflake connection
- Server: company.snowflakecomputing.com
- Account: company
- User: matillion_etl
- Private key: [upload downloaded private key]
- Database: RAW_DB (or starting database)
- Warehouse: WH_ETL

**Step 4: InterLock Configuration**
- Click "External Access" → "Integrations" → "Matillion"
- Register Matillion instance
- Enter Matillion user account
- Enter Snowflake service principal used (matillion_etl)
- Enable monitoring

**Step 5: Monitor Data Flows**
- InterLock displays:
  - Last successful Matillion → Snowflake load
  - Load frequency and volume
  - Errors and failures
  - Credit consumption
- Alerts on failed loads

---

### 7. Snowflake Status Monitoring

**Purpose:** Monitor Snowflake platform status and incidents

**Capabilities:**
- Check service status before critical operations
- Get alerts on regional incidents
- Plan maintenance around platform incidents

**Setup Process:**

**Step 1: Enable Integration**
- Click "External Access" → "Integrations" → "Snowflake Status"
- No credentials needed (public API)
- Enable monitoring

**Step 2: Configure Alerts**
- Alert on incidents affecting account region
- Alert on planned maintenance windows
- Receive status change notifications

**Example Use Case:**
```
Task runs at 6am daily
Before running critical load:
  → Check Snowflake status API
  → If incident detected, delay task
  → Retry at next window (6am + 1 hour)
  → Alert ops team of delay with reason
```

---

### 8. Private Key Generation & Management

**Purpose:** Securely generate and manage SSH key pairs for Snowflake authentication

**Capabilities:**
- Generate RSA keys (2048, 3072, 4096 bits)
- Secure storage in encrypted Snowflake stage
- Time-limited presigned URLs for download
- Automatic key rotation reminders
- Fingerprint tracking

**When Needed:**
- Service principals using PKI authentication
- Users with local key-based access
- Integration tools requiring key pairs

**InterLock UI:**
- Click "Security" → "Key Management"
- View all active keys by user/service
- Generate new key:
  - Select key type (RSA 2048/3072/4096)
  - Select key owner (user or service principal)
  - Generate
  - Download public key (for Snowflake user config)
  - Download private key (once, must store securely)
- Key management:
  - View key fingerprint
  - See creation date and age
  - View expiration date (90 days for service principals)
  - Rotate key (generates new pair, disables old)
  - View key usage history (queries executed with key)

**Automated Rotation:**
- Alert at 30 days before expiration
- Automatic rotation available (generate new key, disable old)
- Grace period for consuming systems to update

**Secure Storage:**
- Private keys never logged in Snowflake
- Stored in encrypted stage
- Presigned URL expires (default 1 hour, configurable)
- Audit log of who downloaded key and when

**Example Workflow:**
```
1. Create service principal (dbt_cloud)
2. Generate RSA 3072 key
3. Public key stored in Snowflake user config
4. Private key downloaded and stored in Vault
5. InterLock alerts at 60 days of age
6. At 85 days, generate new key
7. Update dbt Cloud with new key
8. Old key disabled after 7-day grace period
```

---

### 9. Automated SCIM Token Generation (Provisioning)

**Purpose:** Automatically rotate SCIM integration tokens for automated user provisioning

**Special Case:** For SCIM integrations (Azure AD, Okta, etc.) that automatically provision users to Snowflake

**Capabilities:**
- Generate new SCIM token every 4 months
- Automatic delivery to integration (email, webhook)
- No manual token management
- Token expiration handling

**Setup Process:**

**Step 1: Configure SCIM Integration (in Snowflake)**
- Enable SCIM in Snowflake security integrations
- Note SCIM URL and token

**Step 2: Configure in InterLock**
- Click "External Access" → "Integrations" → "SCIM"
- Enter SCIM URL
- Enter current SCIM token
- Confirm IdP (Azure AD, Okta, etc.)

**Step 3: Set Up Automated Rotation**
- Select rotation schedule (default every 4 months)
- Configure notification:
  - Email: scim-support@company.com (receives new token)
  - Webhook: Automatic push to IdP management system (if configured)
  - Slack: Notification to ops team

**Step 4: Automated Process**
Every 4 months:
1. InterLock generates new SCIM token
2. Old token kept for 2-week grace period
3. New token delivered via configured channels
4. Team updates IdP configuration with new token
5. Old token disabled after grace period
6. Process repeats

**No Manual Action Required** after initial setup

---

### 10. Email Integrations (SMTP)

**Purpose:** Send emails from Snowflake stored procedures

**Use Cases:**
- Email notifications from monitoring
- Send credentials to users
- Distribute reports to stakeholders
- Alerts from custom procedures

**Configuration Options:**

**Option A: Snowflake-Native Email**
- Snowflake platform feature (no external dependency)
- Limited formatting
- Built-in

**Option B: SMTP Server**
- Company mail server
- Configure SMTP details
- Authenticate with service account
- Use in stored procedures

**Option C: Cloud Email Services**
- SendGrid, Mailgun, AWS SES, etc.
- API-based
- Typically more reliable than SMTP

**InterLock Setup:**
- Click "External Access" → "Integrations" → "Email"
- Select email method
- For SMTP: Enter server, port, credentials
- For API: Enter API key/token
- Set "From" address
- Test email delivery
- Configure reply-to address
- Save integration

**Usage in Procedures:**
```sql
CALL send_email(
  to_address => 'manager@company.com',
  subject => 'New User Access Granted',
  body => 'User John Doe has been granted ANALYST role',
  from_address => 'alerts@company.snowflake.local'
);
```

---

### 11. Azure Service Principal Integration

**Purpose:** Authenticate Azure services to Snowflake or vice versa

**Capabilities:**
- Azure service principal connects to Snowflake
- Snowflake accesses Azure services (KeyVault, Storage, etc.)
- Federated identity for zero-trust scenarios

**Setup Process:**

**Scenario 1: Azure Service Principal → Snowflake**
1. Create service principal in Azure AD
2. Create service principal in Snowflake (key pair auth)
3. Grant Snowflake roles to service principal
4. Configure Azure service principal to authenticate with Snowflake credentials

**Scenario 2: Snowflake → Azure Service Principal**
1. Create service principal in Azure AD
2. Get credentials (client ID, secret)
3. Store in Snowflake encrypted secret
4. Use in stored procedures to access Azure APIs

**InterLock Configuration:**
- Click "External Access" → "Integrations" → "Azure"
- Select scenario
- Provide Azure tenant ID
- Provide credentials
- Test connectivity
- Save integration

---

## Custom Webhook Integrations

**Purpose:** Send alerts to custom webhooks (Splunk, DataDog, etc.)

**Capabilities:**
- Generic webhook configuration
- Custom payload formatting
- Authentication (API key, OAuth token)
- Retry logic for failed sends

**Setup Process:**

**Step 1: Define Webhook**
- Click "External Access" → "Webhooks"
- Create new webhook
- Name: "Splunk_Monitoring"
- URL: https://splunk.company.com/services/collector
- Authentication: Bearer token
- Method: POST
- Custom headers: {"Content-Type": "application/json"}

**Step 2: Map to Alerts**
- Configure which monitoring modules use this webhook
- Select which alert types send to this webhook
- Customize payload format

**Step 3: Test**
- Send test payload
- Verify receipt in external system
- Confirm formatting

**Example Payload:**
```json
{
  "timestamp": "2024-06-05T06:00:00Z",
  "alert_type": "RBAC_DRIFT",
  "severity": "MEDIUM",
  "summary": "3 missing roles detected",
  "details": {
    "missing_roles": ["SC__FINANCE__OWNER", "SC__SALES__READER"],
    "missing_grants": 7,
    "stale_roles": 2
  },
  "source": "InterLock",
  "link": "https://interlock/rbac/drift/latest"
}
```

---

## Credential Management Best Practices

1. **Use Service Principals** for all external integrations (not users)
2. **Rotate Credentials Regularly** - Key pairs every 90 days, tokens every 1 year
3. **Never Log Credentials** - They're never shown in query history
4. **Use Secrets Storage** - Store credentials in Snowflake encrypted secrets
5. **Audit Access** - Monitor all integration usage
6. **Disable Unused Integrations** - Remove access for decommissioned tools
7. **Use Network Rules** - Whitelist only needed endpoints
8. **MFA/TLS** - Require encryption for external connections

---

## Related Features

- **User Management:** Service principals created here, used in integrations
- **Monitoring:** Notifications sent via integrations
- **Governance:** Integration usage tracked for SOD/compliance
- **Audit & Compliance:** All outbound access logged


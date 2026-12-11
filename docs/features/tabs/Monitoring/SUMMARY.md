# Executive Breakdown of Monitoring Features by Tab

## 1. RBAC Drift & Access Hierarchy Tab
* **Management Difficulties Addressed:** Out-of-band DDL statements (`GRANT ROLE` / `GRANT PRIVILEGE`) executed manually in database consoles; role hierarchy distortions; days spent manually comparing `SHOW GRANTS` against baseline matrices before audits.
* **Core Governance Features:**
  * **Continuous & Micro-Event Scanning:** Daily scheduled scans plus near-instant triggers on `GRANT%` DDL events in `ACCOUNT_USAGE.QUERY_HISTORY`.
  * **Visual Hierarchy Tree Diff Inspector:** Side-by-side node tree comparison between Desired InterLock State and Actual Engine State.
  * **1-Click Auto-Reconciliation:** Generates exact `REVOKE` DDL scripts to restore database baseline or create Git PRs.

## 2. Task Monitoring Tab
* **Management Difficulties Addressed:** Silent scheduled task failures; failure cascades in Directed Acyclic Graphs (DAGs) causing child tasks to skip; long-running overlapping tasks consuming compute credits.
* **Core Governance Features:**
  * **Account-Wide Fleet Discovery:** Ingests task execution history from `ACCOUNT_USAGE.TASK_HISTORY` across all schemas.
  * **Visual DAG Graph Inspector:** Hierarchical graph visualizer showing parent-child task execution states and failure propagation.
  * **Task State Workbench:** 1-click controls to `RESUME`, `SUSPEND`, or force immediate execution (`EXECUTE TASK`).

## 3. Alert Monitoring Tab
* **Management Difficulties Addressed:** Snowflake Alerts (`CREATE ALERT`) failing silently due to underlying schema changes; alert notification fatigue; misconfigured condition queries firing repeatedly.
* **Core Governance Features:**
  * **Alert Fleet Telemetry:** Tracks condition status (`TRIGGERED`, `CLEARED`, `ERROR`) and action execution state (`SUCCESS`, `FAILED`).
  * **Dry-Run Condition Sandbox:** Executes alert SQL condition queries safely to verify threshold evaluation before firing webhooks.
  * **Lifecycle Controls:** 1-click controls to modify conditions, resume, or suspend failing alerts.

## 4. Data Ingestion Tab
* **Management Difficulties Addressed:** Snowpipe or streaming pipelines stalling silently due to expired cloud storage IAM keys or malformed JSON payloads; credit burn from processing millions of tiny files.
* **Core Governance Features:**
  * **Ingestion Fleet Overview:** Ingests pipe telemetry via `PIPE_USAGE_HISTORY` and `COPY_HISTORY` to display real-time throughput (GB/hr).
  * **File-Level Load Forensics:** Captures exact failed file paths, stage locations, and parse error descriptions.
  * **Pipe Refresh & Lifecycle Control:** 1-click execution to pause, resume, or force pipe re-indexing (`ALTER PIPE ... REFRESH`).

## 5. Trust Center Tab
* **Management Difficulties Addressed:** Native Snowflake Trust Center scanner findings (CIS Benchmarks, Threat Intelligence) lingering unassigned; discrepancies between cloud security benchmarks and internal corporate rules.
* **Core Governance Features:**
  * **Native Telemetry Ingestion:** Maps evaluations from `SNOWFLAKE.TRUST_CENTER` views into an executive security score.
  * **Exception Management Workflow:** Allows compliance leads to approve temporary business exceptions with expiration dates and justification notes.
  * **1-Click Remediation DDL:** Generates corrective DDL scripts to fix non-compliant account or password parameters.

## 6. Access History & Lineage Tab
* **Management Difficulties Addressed:** Users querying database views without security teams knowing which underlying physical tables and PII columns were actually read; high query latency when querying raw `ACCESS_HISTORY` JSON; bulk data exfiltration.
* **Core Governance Features:**
  * **High-Performance Column Search:** Parses `ACCOUNT_USAGE.ACCESS_HISTORY` JSON to track column access (e.g., `SSN`, `SALARY`) across all nested views.
  * **Visual Object Lineage Inspector:** Maps data flow from underlying physical tables through secure views to executing queries.
  * **Exfiltration Alerting:** Flags bulk data reads ($>100k$ rows) and `COPY INTO @stage` unload commands.

## 7. Login History & Telemetry Tab
* **Management Difficulties Addressed:** Detecting credential stuffing and brute-force attacks; impossible travel events (geographic IP hopping); service accounts logging in interactively via web browsers.
* **Core Governance Features:**
  * **Authentication Error Profiling:** Ingests `ACCOUNT_USAGE.LOGIN_HISTORY` and categorizes failure codes.
  * **Brute-Force Detector:** Flags IP addresses registering $>10$ failed password attempts within 15 minutes.
  * **Interactive GeoIP Origin Map:** Maps incoming connections against threat intelligence databases.

## 8. Notifications Tab
* **Management Difficulties Addressed:** Alert fatigue from unmanaged notifications; critical security events sent only via email; silent webhook delivery failures.
* **Core Governance Features:**
  * **Multi-Channel Integration Catalog:** Native integrations for Slack, Microsoft Teams, PagerDuty, Datadog, and Email SMTP.
  * **Granular Routing Matrix:** Routes alerts by Event Category (RBAC Drift, Ingestion Failure, SoD Violation) and Severity (Critical, High, Medium).
  * **Asynchronous Webhook Retries & DLQ:** Retries failed webhook deliveries with exponential backoff and stores undeliverable messages in a Dead-Letter Queue.

## 9. Configuration & Dashboard Tab
* **Management Difficulties Addressed:** Heavy telemetry collection queries burning excessive virtual warehouse credits; uncoordinated background monitoring schedules; lack of consolidated executive status views.
* **Core Governance Features:**
  * **Executive Observability Dashboard:** Consolidated widget layout summarizing health across all monitoring pillars.
  * **Monitoring Cost Guardrails:** Assigns dedicated low-cost virtual warehouses (`XSMALL`) and enforces monthly credit caps.
  * **Log Retention Policy Manager:** Configures retention windows for historical audit telemetry (90 days, 365 days, 7 years).

```

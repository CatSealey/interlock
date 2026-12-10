# Change Requests & DDL Automation Tab

## 1. Overview & Business Value
The **Change Requests** tab introduces formal change management and DDL deployment automation to data platform administration. It prevents unauthorized out-of-band schema and permission changes, enforces pre-execution risk analysis, and integrates directly with enterprise ITSM engines like ServiceNow and Jira.

---

## 2. Management Difficulties Addressed
* **Uncontrolled Out-of-Band DDL Execution:** Engineers executing direct `GRANT` or `ALTER` statements directly in production tools bypassing security controls.
* **Lack of Blast Radius Analysis:** Applying DDL updates without understanding which downstream reports, dashboards, or service accounts will break.
* **Manual Approval Bottlenecks:** Security teams overwhelmed by high-volume, low-risk access requests delaying business operations.
* **Audit Disconnect:** Inability to link a database privilege change back to an approved ITSM change ticket.

---

## 3. Core Governance Features & Controls

### 3.1. Change Request Management Engine
* **Dual-Workflow Engine:**
  * *Standard Self-Service Stream:* Automated evaluation and auto-approval for low-risk, pre-approved template changes.
  * *High-Risk Elevation Stream:* Requires multi-stage explicit sign-off for actions involving administrative roles, sensitive data schemas, or bulk permission drops.
* **Emergency "Break-Glass" Workflow:** Accelerated approval track for production incident resolution with mandatory 24-hour retrospective audit logging.

### 3.2. Automated Blast Radius & DDL Differential Preview
* Calculates exact SQL diff (`GRANT`, `REVOKE`, `CREATE`, `DROP`) before submission.
* **Impact Analysis Engine:** Identifies affected downstream users, service accounts, BI dashboards (e.g., Tableau, PowerBI), and ETL pipelines.

### 3.3. Enterprise ITSM Integration
* Native bi-directional sync with **ServiceNow Change Management** and **Jira Service Management**.
* Validates ticket state (e.g., `State == Approved`) prior to enabling scheduled DDL execution in target databases.

### 3.4. Scheduled Execution & Rollback Engine
* Schedule automated DDL deployment during low-traffic maintenance windows.
* Generates paired down-migration / rollback SQL scripts automatically for instant recovery in case of deployment failure.

---

## 4. Change Request Decision Matrix

| Request Type | Risk Profile | Target Scope | Approval Path | Auto-Execution |
| :--- | :--- | :--- | :--- | :--- |
| **Standard Schema Read Access** | Low | Non-Sensitive Dev/Test Schema | Auto-Approved if Manager Approves | Instant |
| **Production Data Access** | Medium | Prod Analytics Gold Layer | Data Owner + Security Sign-off | Scheduled Window |
| **Role Ownership Transfer** | High | Database Core Schema | Data Owner + CISO + ITSM Ticket | Scheduled Window |
| **Admin Privilege Grant** | Critical | `ACCOUNTADMIN` / `SECURITYADMIN` | Dual-Executive Approval (Four-Eyes) | Immediate with Audit Alert |

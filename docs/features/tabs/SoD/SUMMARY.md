# Executive Breakdown of SoD Governance Features by Tab

Below is a summary of how each specification addresses real-world governance pain points, provides complete control plane functionality, and abstracts logic for multi-database expansion (Snowflake, Databricks, BigQuery, PostgreSQL).

---

## 1. Conflict Matrix & Rule Definition Tab
* **Key Difficulties Addressed:** Nested role hierarchy inheritance masking toxic pairs, defining coarse role conflicts vs. fine-grained privilege conflicts, static vs. dynamic rule evaluation, and cloud platform lock-in.
* **Core Governance Features:**
  * **N x N Visual Conflict Grid:** Color-coded severity matrix (Critical, High, Medium, Low) mapping incompatible roles and privileges.
  * **Privilege-Level & Role-Level Rule Engine:** Supports basic role pairs (e.g., `TRADER` vs `APPROVER`) and explicit DDL privilege combinations (e.g., `INSERT ON PAYOUTS` vs `UPDATE ON PAYOUT_APPROVALS`).
  * **Recursive Hierarchy Resolution:** Directed Acyclic Graph (DAG) traversal engine that recursively evaluates Snowflake `GRANT ROLE` chains to detect hidden toxic paths.
  * **Pre-Built Regulatory Templates:** Out-of-the-box rule catalogs tailored for **SOX** (Finance), **HIPAA** (Healthcare), **PCI-DSS**, and **FedRAMP**.

---

## 2. Violation Scanner & Drift Detection Tab
* **Key Difficulties Addressed:** "Access Drift" caused by out-of-band role grants executed directly in database consoles, difficulty visualizing multi-tier inheritance chains, alert fatigue, and manual remediation overhead.
* **Core Governance Features:**
  * **Continuous & Event-Driven Scanning:** Scheduled background scans combined with real-time triggers on Snowflake `ACCOUNT_USAGE.GRANTS_TO_USERS` DDL events.
  * **Toxic Path Graph Inspector:** Interactive node-and-edge visualizer showing exact role inheritance links from user down to conflicting roles.
  * **Access Drift Detector:** Flags discrepancies between desired governance state in InterLock and actual database grant states.
  * **1-Click Auto-Remediation:** Generates and executes minimal-impact `REVOKE ROLE` DDL statements to break toxic links directly or via Git PR workflows.

---

## 3. Break-Glass Exceptions Tab
* **Key Difficulties Addressed:** Operational paralysis during emergencies, permanent "temporary" exceptions, single-approver abuse, vague business justifications, and missing automated access revocation.
* **Core Governance Features:**
  * **Risk-Based Max Duration Enforcement:** Enforces strict expiration caps based on risk tier (e.g., Max 8 hours for Critical Risk, 24 hours for High Risk).
  * **Mandatory ITSM Ticket Linking:** Prevents request submission without a valid Jira or ServiceNow incident ticket number.
  * **Dual-Approval Workflow Engine:** Multi-signature approval chains requiring Department Head and Compliance Officer sign-offs with self-approval prohibition.
  * **Auto-Revocation Timer:** Asynchronous countdown scheduler that triggers automatic Snowflake `REVOKE` DDL commands instantly when time expires.
  * **Compensating Control Binding:** Automatically enables verbose statement logging on the user's active warehouse during the break-glass window.

---

## 4. Exception Audit & Activity Monitoring Tab
* **Key Difficulties Addressed:** Unmonitored query execution during active exceptions, audit failures due to lack of evidence, missing post-mortem reviews, and fragmented audit telemetry across platforms.
* **Core Governance Features:**
  * **Targeted Activity Telemetry Stream:** Captures exact SQL text, executing role, warehouse used, and rows affected from `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`.
  * **Toxic Execution Pattern Detector:** Cross-role query correlation engine that flags self-approval events (e.g., user creating an invoice under Role A and approving it under Role B within the same window).
  * **Post-Mortem Attestation Workbench:** Required compliance review workflow with formal "Attest & Close" or "Escalate to Security" sign-off options.
  * **1-Click Auditor Compliance Package:** Exports cryptographically signed audit evidence packs (SOX, SOC2, HIPAA) containing ticket references, dual approvals, full execution logs, and auditor sign-offs.

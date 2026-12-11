# Executive Breakdown of Migration Studio Features by Tab

## 1. Assessment Tab
* **Management Difficulties Addressed:** Opaque legacy environments ("dark roles"); over-privileged accounts; moving baseline targets during long planning phases; fear of breaking unknown production pipelines.
* **Core Governance Controls:**
  * **Exhaustive Multi-Scope Scanner:** Conducts read-only scans across 12 security scopes (roles, privileges, RLS, masking, warehouses, auth policies).
  * **Finding Triage & Risk Matrix:** Automatically categorizes security issues (Critical, High, Medium, Low) and flags orphaned or ownerless roles.
  * **Historical Access Correlation:** Correlates 90–365 days of query history to identify dormant access paths.
  * **Baseline Snapshotting & Drift Log:** Captures immutable snapshot baselines and flags out-of-band source changes during planning.

## 2. Import & Normalize Tab
* **Management Difficulties Addressed:** Duplicate/redundant legacy roles; over-broad "kitchen sink" roles; migration management via un-auditable spreadsheets; inconsistent role naming.
* **Core Governance Controls:**
  * **Staging Mapping Workbench:** Categorizes legacy roles into explicit outcomes: Adopt (1:1), Merge (N:1), Split (1:N), Retire (1:0), or Exclude.
  * **AI Overlap & Redundancy Inspector:** Computes role similarity indices to identify redundant legacy roles for consolidation.
  * **Usage-Based Split Recommender:** Uses query logs to recommend splitting over-privileged roles into least-privilege structures.
  * **Naming Rule Enforcer:** Automatically standardizes target role names according to enterprise naming rules.

## 3. Plan & Dry Run Tab
* **Management Difficulties Addressed:** High risk of unintended outages; circular role dependencies; separation-of-duties (SoD) breaches; all-or-nothing "big bang" cutover risks.
* **Core Governance Controls:**
  * **Phased Plan Generator:** Builds dependency DAGs and organizes execution into logical, reversible phases with pre-generated rollback DDLs.
  * **8-Point Simulation Suite:** Runs automated pre-flight checks (`PERMISSIONS_MATCH`, `CYCLE_DETECTION`, `SOD_COMPLIANCE`, `PARENT_VALIDATION`, etc.).
  * **Access Impact Matrix:** Simulates user-by-user before-and-after permissions to guarantee zero unexpected access loss.
  * **Formal Approval Gate:** Gating mechanism requiring digital sign-off with attached dry-run evidence before execution.

## 4. Staged Execution Tab
* **Management Difficulties Addressed:** Partial-failure ambiguity mid-script; rigid maintenance window constraints; concurrent manual changes in source database; lack of execution visibility.
* **Core Governance Controls:**
  * **Step-Locked Phase Engine:** Enforces strict sequential phase execution with pre-flight lock checks.
  * **Real-Time Statement Console:** Logs execution duration, SQL statements, affected objects, and Snowflake `QUERY_ID`s live.
  * **1-Click Rollback Capabilities:** Enables single-phase or full-plan reversal using pre-validated rollback scripts.
  * **Automated Fault Containment:** Halts execution immediately upon statement failure to prevent corrupting database state.

## 5. Cleanup Tab
* **Management Difficulties Addressed:** Permanent technical debt from surviving legacy roles; fear of dropping service account roles; accidental deletion without backup code; unmonitored sunsetting.
* **Core Governance Controls:**
  * **5-Stage Retirement Lifecycle:** Enforces a structured pipeline: Quarantine $ightarrow$ Drain $ightarrow$ Observe $ightarrow$ Revoke $ightarrow$ Drop.
  * **Real-Time Dormancy Telemetry:** Verifies zero query activity during observation windows prior to final deletion.
  * **Automated DDL Archival:** Preserves full `CREATE ROLE ...` recreation scripts for all dropped objects.
  * **Cleanup Manifest Logging:** Generates formal sign-off reports detailing dropped objects, timestamps, and authorization.

## 6. Sector-Specific Migration Tab
* **Management Difficulties Addressed:** Non-compliant migration models requiring costly post-migration remediation; audit evidence gaps; inability of standard models to fit regulated industry workflows.
* **Core Governance Controls:**
  * **Sector Role Packs:** Pre-configured security overlays for Finance (SOX/PCI), Healthcare (HIPAA/PHI), and Tech/SaaS (SOC2/ISO).
  * **Regulatory Policy Overlay Studio:** Enforces domain-specific segregation of duties, masking, and row access rules.
  * **Compliance Audit Evidence Exporter:** Generates ready-to-submit compliance evidence bundles for external auditors.

## 7. Post-Migration Validation Tab
* **Management Difficulties Addressed:** Unverified "done" claims; delayed access regressions; immediate decay of newly migrated access models; audit documentation scramble.
* **Core Governance Controls:**
  * **Empirical Access Comparison:** Re-scans target environment and compares live effective access against pre-migration baselines.
  * **Master Audit Package Exporter:** Bundles baselines, mappings, dry runs, approvals, SQL logs, and check scores into a single tamper-proof package.
  * **Continuous Drift Handover:** Seamlessly enrolls migrated target structures into InterLock's continuous drift monitoring engine on day one.

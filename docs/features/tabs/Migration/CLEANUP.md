# Cleanup Tab - Detailed Governance Features

## Overview
The **Cleanup** tab provides a safe, phased workflow for decommissioning legacy roles, unneeded grants, and obsolete security policies post-migration. It solves the critical problem of legacy technical debt surviving indefinitely out of fear of breaking unknown dependencies.

---

## 1. Management Difficulties Addressed

* **Permanent Legacy Debt:** Legacy roles remaining in production for years "just in case", resulting in dual access models that double auditing complexity.
* **Fear of Deleting Non-Human Service Access:** Hesitation to drop legacy service account roles due to unknown background batch scripts or cron jobs.
* **Accidental Loss of Recovery Code:** Dropping database objects permanently without retaining exact DDL recreation statements for emergency recovery.
* **Unmonitored Sunset Windows:** Lack of structured observation periods between revoking access and permanently dropping objects.

---

## 2. Core Governance Features & Workflow

### A. Staged Retirement Lifecycle Engine
Enforces a safe 5-stage deprecation process for all legacy objects marked `Retire`:
```
Quarantine → Drain → Observe → Revoke → Drop
```
1. **Quarantine:** Blocks any new user or role grants to the legacy object.
2. **Drain:** Re-routes remaining active users/services to their new InterLock target roles.
3. **Observe:** Enforces a mandatory zero-usage dormancy window (e.g., 30–90 days) backed by query log telemetry.
4. **Revoke:** Strips object privileges while retaining the shell role structure.
5. **Drop:** Executes final `DROP ROLE / DROP POLICY` statements.

### B. Real-Time Dormancy & Usage Monitor
* **Last-Used Verification:** Queries Snowflake `ACCOUNT_USAGE.QUERY_HISTORY` and `ACCESS_HISTORY` immediately prior to any execution step to confirm zero queries were executed using the legacy object in the designated window.
* **Automated Abort on Activity:** If query activity is detected during the observation or revocation phases, the lifecycle automatically pauses and alerts the owner.

### C. Reversible Archival & Manifest Logging
* **Automated DDL Archival:** Generates and stores full `CREATE ROLE ...` recreation scripts for every dropped object in an immutable archive table.
* **Cleanup Manifest Export:** Produces a sign-off report detailing every decommissioned object, exact timestamp, authorization record, and usage evidence.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Migration Studio → Cleanup
 ├── [Tab] Legacy Retirement Pipeline (Kanban view: Quarantine, Drain, Observe, Revoke, Drop)
 ├── [Tab] Dormancy Telemetry Monitor (Real-time query execution checks for retiring roles)
 ├── [Tab] Service Account Claims Workbench (Assign owners to legacy service accounts)
 └── [Tab] Archive & DDL Recovery Library (Searchable recreation statements for dropped objects)
```

1. **Review Decommission Queue:** Verify legacy objects marked `Retire` during normalization.
2. **Initiate Quarantine & Drain:** Place objects into quarantine and migrate remaining users to target roles.
3. **Monitor Observance Window:** Track dormancy metrics over the required 30-day window.
4. **Confirm Drop & Archive:** Execute final drop commands; InterLock archives recreation DDLs and logs the cleanup manifest.

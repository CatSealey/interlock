# Staged Execution Tab - Detailed Governance Features

## Overview
The **Staged Execution** tab governs the live application of an approved migration plan. It executes changes in isolated, sequential phases with real-time progress tracking, statement-level logging, automatic fault containment, and 1-click rollback capabilities.

---

## 1. Management Difficulties Addressed

* **Partial-Failure Ambiguity:** When an execution script fails mid-way, DBAs are left uncertain as to which DDL statements applied and which failed.
* **Inflexible Maintenance Windows:** Monolithic migrations exceeding scheduled maintenance windows, forcing emergency manual aborts.
* **Concurrent Manual Interference:** DBAs or users making manual grant changes in the source database while the automated migration is executing.
* **Lack of Real-Time Visibility:** Absence of statement-level progress tracking during long-running DDL operations.

---

## 2. Core Governance Features & Workflow

### A. Phase-by-Phase Execution Control
* **Step-Locked Execution Engine:** Forces sequential phase execution; phase $N+1$ cannot be triggered until phase $N$ reports `COMPLETED` status.
* **Pre-Flight Lock & Drift Check:** Re-checks target environment locks and verifies no concurrent manual DDL occurred immediately prior to launching a phase.
* **Flexible Multi-Window Execution:** Allows teams to execute early phases (e.g., structure creation) in Window 1 and cutover phases in Window 2 without losing state.

### B. Statement-Level Audit Logging & Monitoring
* **Real-Time Progress Telemetry:** Displays live statement-by-statement execution status, duration, affected object count, and Snowflake query IDs (`QUERY_ID`).
* **Automated Fault Containment:** If a statement throws a database error, the engine immediately halts execution, marks the phase `FAILED`, and prevents downstream steps.

### C. One-Click Phase & Plan Rollback
* **Declared Rollback Point Recovery:** Provides a 1-click "Rollback Phase" option that executes the pre-validated reverse DDL statements recorded during planning.
* **State Recovery & Abort Handling:** Safely restores the environment to the last known good state without requiring full database restore operations.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Migration Studio → Staged Execution
 ├── [Tab] Live Execution Monitor (Phase pipeline, Progress bars, & Run controls)
 ├── [Tab] Statement Console (Real-time SQL logs, Duration, & Snowflake Query IDs)
 ├── [Tab] Rollback Control Center (1-Click phase or full plan reversal)
 └── [Tab] Concurrent Drift Alerts (Live detection of manual out-of-band changes)
```

1. **Select Approved Plan:** Load an `APPROVED` plan in the execution console.
2. **Launch Phase 1:** Trigger phase execution and monitor live statement execution logs.
3. **Validate Phase Completion:** Review statement execution statuses and confirm zero errors before advancing to Phase 2.
4. **Handle Exceptions (if needed):** If an error occurs, review the failed statement log, fix the blocking issue, or trigger 1-click Rollback.

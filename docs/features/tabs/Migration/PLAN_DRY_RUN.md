# Plan & Dry Run Tab - Detailed Governance Features

## Overview
The **Plan & Dry Run** tab translates normalized mapping decisions into a sequenced, multi-phase execution plan and executes pre-flight simulations to prove safety, compliance, and zero unexpected access loss before touching production.

---

## 1. Management Difficulties Addressed

* **High Risk of Unintended Outages:** Fear that a migration step will accidentally revoke required access for critical business users or automated pipelines.
* **Circular Dependencies & Order-of-Execution Failures:** Complex role hierarchies failing midway through execution because parent roles or dependencies do not exist yet.
* **Separation-of-Duties (SoD) & Regulatory Violations:** Role consolidations accidentally merging conflicting duties (e.g., developer + release approver).
* **All-or-Nothing "Big Bang" Cutover Risk:** Monolithic migration scripts that leave the environment in an inconsistent, partially applied state if an error occurs.

---

## 2. Core Governance Features & Workflow

### A. Phased Plan Generator & Sequencing Engine
* **Automated Dependency Graphing:** Builds a Directed Acyclic Graph (DAG) of all target objects to determine the precise execution sequence.
* **Phased Step Construction:** Groups DDL/DML statements into distinct, manageable phases (e.g., Phase 1: Create Target Structure, Phase 2: User Re-assignment, Phase 3: Privilege Mapping).
* **Explicit Rollback Declarations:** Every phase automatically generates a paired, pre-validated Rollback script to ensure complete reversibility.

### B. Pre-Flight Simulation & Validation Matrix
Executes an automated suite of 8 critical validation checks against the planned state:
1. `PERMISSIONS_MATCH` & `ACCESS_STABILITY`: Simulates effective permissions before vs. after to guarantee zero unintended access loss or escalation per user.
2. `CYCLE_DETECTION`: Verifies no circular role inheritance loops exist in the target hierarchy.
3. `PARENT_VALIDATION`: Confirms every assigned parent role will exist prior to grant execution.
4. `SOD_COMPLIANCE`: Checks target user-role combinations against corporate Separation-of-Duties policy rules.
5. `ORPHAN_DETECTION`: Identifies any target roles that would be created without users or permissions.
6. `PRIVILEGE_CONFLICT`: Flags contradictory or mutually exclusive grants across merged roles.
7. `NAMING_CONFLICT`: Verifies target object names do not collide with existing database objects.

### C. Formal Approval Gate & Dry-Run Sign-Off
* **Approval Gating:** The plan cannot transition to `EXECUTING` status without explicit digital sign-off from designated Business Owners and Security Lead.
* **Dry-Run Evidence Bundle:** Generates a downloadable compliance verification packet containing the dry-run simulation diff, impact report, and validation check scores.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Migration Studio → Plan & Dry Run
 ├── [Tab] Phased Plan View (DAG visualizer, Phase breakdown, & Rollback points)
 ├── [Tab] Validation & Simulation Engine (8-point automated pre-flight checks)
 ├── [Tab] Access Impact Matrix (User-by-user before-and-after permission diffs)
 └── [Tab] Approval Workbench (Attach dry-run evidence, request sign-off)
```

1. **Generate Phased Plan:** Click "Build Plan" to generate sequenced execution phases from normalized mappings.
2. **Execute Dry Run Simulation:** Run the validation check suite to simulate execution against target metadata.
3. **Inspect Access Impact Matrix:** Verify that zero authorized business users lose required access.
4. **Submit for Approval:** Lock the plan and route the dry-run evidence bundle to executive approvers.

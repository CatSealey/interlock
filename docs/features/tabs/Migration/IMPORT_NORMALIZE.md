# Import & Normalize Tab - Detailed Governance Features

## Overview
The **Import & Normalize** tab provides a controlled staging environment where chaotic legacy access structures are imported, cleaned, and mapped to the standardized InterLock role and permission architecture. It ensures that every legacy role is explicitly categorized and restructured based on evidence rather than guesswork.

---

## 1. Management Difficulties Addressed

* **Role Proliferation & Redundancy:** Multiple legacy roles granting identical or 90% overlapping permissions under slightly different names across business units.
* **Over-Broad "Kitchen Sink" Roles:** Single roles granting write/admin access across completely unrelated databases and schemas.
* **Migration by Spreadsheet:** Mapping legacy roles in static spreadsheets leads to lost decisions, lack of auditability, and human translation errors.
* **Inconsistent Naming Standards:** Lack of uniform naming conventions makes managing role hierarchies at scale impossible post-migration.

---

## 2. Core Governance Features & Workflow

### A. Staging Control Engine & Mappings
* **Isolated Staging Area:** Ingests raw metadata from the *Assessment* baseline into InterLock staging control tables without impacting production.
* **Explicit Lifecycle Mapping Categorization:** Every imported legacy object must be assigned one of five explicit migration outcomes:
  1. **Adopt:** Migrate the legacy role directly into a managed InterLock role (1:1).
  2. **Merge:** Combine multiple overlapping legacy roles into a single standardized functional/access role (N:1).
  3. **Split:** Breakdown an over-privileged legacy role into multiple least-privilege roles (1:N).
  4. **Retire:** Mark obsolete/dormant roles for decommissioning during cleanup (1:0).
  5. **Exclude:** Explicitly bypass non-governed objects (e.g., vendor staging schemas, sandbox areas).

### B. AI-Assisted Mapping & Overlap Detection
* **Role Similarity Index:** Computes Jaccard similarity coefficients across permission sets to identify redundant legacy roles eligible for merging.
* **Usage-Based Split Recommender:** Analyzes actual query execution history to recommend splitting over-privileged roles (e.g., separating `READ` permissions actually used by analysts from unexercised `DROP` privileges).
* **Automated Naming Convention Enforcer:** Auto-generates standardized target role names based on InterLock enterprise rules (e.g., `DB__[DATABASE]__[LEVEL]`, `SC__[SCHEMA]__[LEVEL]`).

### C. Normalization Coverage Telemetry & Decision Audit Trail
* **Completion Tracking:** Real-time progress bar showing mapped vs. unmapped legacy objects (`Normalized %`).
* **Decision Governance Logging:** Every mapping decision records the author, business justification, time, and dry-run validation status in an immutable audit table.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Migration Studio → Import & Normalize
 ├── [Tab] Staging Queue & Unmapped Objects (Filter by Database, Type, & Usage)
 ├── [Tab] Role Mapping Studio (Interactive Workbench: Adopt, Merge, Split, Retire)
 ├── [Tab] Overlap & Redundancy Inspector (Clustered roles with high permission overlap)
 └── [Tab] Standardized Naming Rule Config (Enforce custom prefix/suffix patterns)
```

1. **Import Baseline Data:** Pull in the verified assessment snapshot into the staging control workbench.
2. **Review Overlap Suggestions:** Inspect auto-detected redundant roles and apply bulk "Merge" actions.
3. **Execute Least-Privilege Splits:** Select over-privileged legacy roles and use query history data to define clean "Split" target roles.
4. **Approve Mapping Manifest:** Ensure 100% normalization coverage before advancing to the *Plan & Dry Run* stage.

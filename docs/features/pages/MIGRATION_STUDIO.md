# Migration Studio & Legacy Environment Conversion

## Overview

Migration Studio takes an existing, organically-grown access model and converts it into the InterLock governance model without interrupting the people who depend on it. It covers the full arc — scan the legacy estate, import and normalise what is there, plan and simulate the change, execute it in reversible stages, retire what is left, and prove afterwards that nobody gained or lost access unintentionally.

The page exists because the hardest migrations are not technical. Nobody knows why role `FIN_TEAM_TEMP_2019` exists, the person who created it has left, and removing it might break a dashboard the board reads every Monday. Migration Studio is built around that reality: every step is evidence-producing, reversible, and safe to pause.

Snowflake is the first supported source and target. The domain model is provider-agnostic (`source_system` and `target_system` are recorded per plan), so the same assessment → normalise → plan → execute → validate workflow will carry to other platforms as they are added.

---

## Migration Lifecycle

A migration plan moves through a fixed set of states, so its position is never ambiguous:

`PENDING` → `ASSESSMENT` → `PLANNING` → `EXECUTING` → `VALIDATING` → `COMPLETED`

with `FAILED` and `ROLLED_BACK` as terminal outcomes. Individual phases carry their own status (`NOT_STARTED`, `IN_PROGRESS`, `COMPLETED`, `FAILED`, `ROLLED_BACK`), so a partially-executed migration is fully describable rather than "somewhere in the middle".

**Plan-level governance:**
- Named plan with description, source system and target system
- Business owner accountable for the outcome
- Approval status (`PENDING`, `APPROVED`, `REJECTED`) gating execution
- Created/updated by and when, for the audit trail
- Completion percentage derived from phase status
- Phases cannot be executed out of sequence or before their dependencies complete

---

## Core Capabilities

### 1. Assessment

**Purpose:** Establish the truth about the legacy environment before changing anything

**Functionality:**
- Full read-only scan of the source environment — no writes, safe to run repeatedly
- Inventory counts across roles, users, and privilege grants
- Findings raised per issue with severity, category, and affected object
- Re-runnable to show whether the estate is drifting while the migration is planned
- Snapshot retained against the plan so later stages compare against a fixed baseline

**Assessment Scopes:**
| Scope | What it captures |
|---|---|
| `ACCOUNT_ROLES` | Account-level roles and their hierarchy |
| `DATABASE_ROLES` | Database-scoped roles |
| `SCHEMA_ROLES` | Schema-scoped roles |
| `USER_ASSIGNMENTS` | Which users hold which roles |
| `ROLE_ASSIGNMENTS` | Role-to-role inheritance |
| `PRIVILEGES` | Object-level privilege grants |
| `RLS_POLICIES` | Row access policies and their bindings |
| `MASKING_POLICIES` | Column masking policies |
| `NETWORK_POLICIES` | IP allow/deny rules |
| `AUTH_POLICIES` | Authentication and MFA enforcement |
| `WAREHOUSES` | Compute and its assignment |
| `RESOURCE_MONITORS` | Spend controls |

**Governance Problems It Solves:**
- **Nobody knows what exists.** Scans are exhaustive rather than sampled, so the count is defensible.
- **Unused access looks identical to critical access.** Findings are correlated with access history so a role nobody has used in 12 months is visibly different from one used hourly.
- **Ownerless objects.** Roles with no identifiable owner are flagged early, when there is still time to find one.
- **Assessment goes stale.** The estate keeps changing during a long migration; re-scanning and diffing against the baseline surfaces new objects created after planning began.

**Automation Level:** Fully automated scan; findings triage is a human decision

**Dependencies:** Read access to account metadata and usage views for the source platform

---

### 2. Import & Normalize

**Purpose:** Translate legacy structures into the InterLock model, deciding explicitly what each legacy object becomes

**Functionality:**
- Import assessed objects into staging control tables
- Map each legacy role to its InterLock equivalent, with the mapping recorded as data rather than inferred at execution time
- Normalisation percentage reported so partial coverage is visible
- Unmapped and ambiguous objects held back rather than silently dropped
- Naming convention enforcement (`DB__[DATABASE]__[LEVEL]`, `SC__[SCHEMA]__[LEVEL]`)
- Iterative: re-import as mappings are corrected, without restarting the migration

**Mapping Decisions Per Legacy Role:**
- **Adopt** — becomes a managed InterLock role as-is
- **Merge** — collapses into an existing target role alongside others
- **Split** — one over-broad legacy role becomes several least-privilege roles
- **Retire** — carries no forward equivalent and will be removed at cleanup
- **Exclude** — deliberately left unmanaged (sandpits, vendor-owned objects)

**Governance Problems It Solves:**
- **Legacy roles rarely map 1:1.** Merge and split are first-class outcomes, not workarounds.
- **Duplicate roles with different names.** Overlap detection groups roles granting effectively identical privileges so they can be merged deliberately.
- **Over-privileged legacy roles.** Actual-versus-granted privilege comparison shows what a role really needs, making least-privilege splits evidence-based.
- **Naming chaos.** Convention violations are surfaced as a list to resolve, not a wall of errors at execution time.
- **Migration by spreadsheet.** Mappings live in control tables with authorship and history, so a decision made in week two is still explicable in month six.

**Automation Level:** Semi-automated — high-confidence mappings suggested automatically, every mapping confirmed by a human

---

### 3. Plan & Dry Run

**Purpose:** Turn mappings into a sequenced, reversible plan, and prove it is safe before touching production

**Functionality:**
- Generate a phased migration plan from the normalised mappings
- Each phase carries a number, name, description, dependencies, and status
- Rollback points declared per phase; phases without one are called out explicitly
- Dry run simulates the full plan and reports what would change, with no writes
- Plans are re-generatable as mappings change, with the diff against the previous version visible

**Validation Checks:**
| Check | Catches |
|---|---|
| `CYCLE_DETECTION` | Role hierarchies that would grant into themselves |
| `PARENT_VALIDATION` | Grants referencing a parent role that will not exist yet |
| `ORPHAN_DETECTION` | Roles left with no users and no purpose |
| `PRIVILEGE_CONFLICT` | Contradictory grants across merged roles |
| `NAMING_CONFLICT` | Target names already in use |
| `PERMISSIONS_MATCH` | Effective access after migration differing from before |
| `SOD_COMPLIANCE` | Combinations that would breach separation-of-duties rules |
| `ACCESS_STABILITY` | Users who would gain or lose access unintentionally |

**Governance Problems It Solves:**
- **"Will anyone lose access?" is the question that stalls migrations.** `PERMISSIONS_MATCH` and `ACCESS_STABILITY` answer it per user, per object, before execution — a report an approver can actually sign.
- **Silent privilege escalation.** Merging roles is the easiest way to accidentally widen access; conflicts are surfaced as blockers rather than discovered later.
- **Ordering mistakes are expensive.** Dependency validation prevents phases that would fail halfway and leave the estate inconsistent.
- **Big-bang risk.** Phasing is mandatory, so the plan is a sequence of small reversible steps rather than one irreversible cutover.
- **SoD regressions.** Migration is where separation-of-duties quietly breaks; the rules are enforced against the *planned* state, not just the current one.

**Approval Gate:** A plan cannot move to `EXECUTING` until approval status is `APPROVED`, with the dry-run evidence attached to that approval

**Automation Level:** Fully automated generation and simulation; approval is human

---

### 4. Staged Execution

**Purpose:** Apply the plan one phase at a time, with the ability to stop or reverse at any point

**Functionality:**
- Execute a single phase, not the whole plan, per action
- Pre-flight re-check that the phase is still executable and its dependencies are complete
- Live progress and per-statement results as the phase runs
- Automatic halt on failure, leaving the plan in a describable state
- Rollback to the phase's declared rollback point
- Full statement-level log of what was executed, by whom, and when

**Execution Guarantees:**
- Phases run in sequence; out-of-order execution is refused by the domain model
- A failed phase blocks subsequent phases until resolved or rolled back
- Every phase records status transitions, so progress survives a lost session
- Completion percentage always reflects real applied state

**Governance Problems It Solves:**
- **No safe abort point.** Because phases are the unit of execution, "stop for now" is always available and always leaves a coherent state.
- **Partial failure ambiguity.** Statement-level logging plus phase status removes the "did that half-apply?" question.
- **Long change windows.** Migration can run across several maintenance windows rather than one heroic weekend.
- **Nobody wants to press the button.** Rollback points declared *before* execution make the decision reversible, which is what unblocks approval in practice.
- **Concurrent manual changes.** Manual grants made during the migration window are detected and reported rather than silently overwritten.

**Automation Level:** Manual trigger per phase, automated execution within the phase

**Dependencies:** Approved plan, successful dry run, elevated privileges on the target platform

---

### 5. Cleanup

**Purpose:** Remove the legacy access model once the new one is proven, without removing anything still in use

**Functionality:**
- Decommission legacy roles, grants, and policies marked `Retire` at normalisation
- Staged retirement: revoke users first, observe, then drop the object
- Usage checks immediately before removal, so anything used recently is held back
- Dependency checks preventing removal of objects still referenced
- Reversible until the final drop, with the recreate statement retained
- Cleanup manifest listing every object removed, when, and on whose authority

**Recommended Retirement Sequence:**
1. **Quarantine** — stop granting the legacy role to anyone new
2. **Drain** — move remaining users to their InterLock equivalent
3. **Observe** — hold for an agreed dormancy window with zero usage
4. **Revoke** — remove privileges but keep the object
5. **Drop** — delete the object, recreate statement archived

**Governance Problems It Solves:**
- **Cleanup never happens.** Legacy roles survive for years "just in case", leaving two access models to govern and audit. Making retirement an explicit tracked phase is what actually closes it out.
- **Fear of breaking something unknown.** The dormancy window converts a guess into evidence: an object with zero usage over the window is safe to remove.
- **Service accounts nobody claims.** Non-human identities are the usual blocker; they are surfaced separately with last-usage evidence and an owner to chase.
- **Irreversible deletion.** Archived recreate statements mean a mistaken drop is recoverable.
- **Two models running forever.** Outstanding legacy objects are reported as a shrinking backlog, so the migration has a visible end.

**Automation Level:** Semi-automated — dormancy checks automated, each removal confirmed

---

### 6. Sector-Specific Migration

**Purpose:** Apply the regulatory and structural expectations of the organisation's sector during migration, not after

**Functionality:**
- Sector selection driving which additional roles, policies, and checks apply
- Sector role packs layered on top of the shared base role template
- Sector-specific validation added to the dry-run check set
- Evidence produced in the shape the relevant regime expects

**Sector Coverage:**
- **Finance** — segregation of duties, trader/approver separation, retention and audit evidence
- **Healthcare** — patient-data minimisation, purpose-of-use restrictions, clinical vs administrative separation
- **Technology** — environment separation (prod/non-prod), customer data isolation, engineer break-glass paths

**Governance Problems It Solves:**
- **Compliance treated as a post-migration project.** Sector rules are enforced against the planned state, so the migrated model is compliant on day one rather than remediated later.
- **Generic role models don't fit regulated work.** Sector packs sit on top of the base template, so shared structure is reused without pretending every sector is the same.
- **Auditors ask for migration evidence.** The plan, dry-run results, approvals, and validation output together form the change record a regulator expects.
- **Rules differ by jurisdiction.** Sector packs are configuration, so regional variants are added without changing the workflow.

**Automation Level:** Automated enforcement once the sector is selected

**Related:** Governance Guides & Templates page (sector guidance, template library)

---

### 7. Post-Migration Validation

**Purpose:** Prove the migration achieved what it promised, and hand over to ongoing governance

**Functionality:**
- Re-run the full validation check set against the migrated environment
- Validation percentage with per-check pass/fail detail
- Before-and-after access comparison per user and per sensitive object
- Findings recorded against the plan for the audit trail
- Handover of the migrated model to continuous drift detection

**Validation Evidence Produced:**
- Effective access before vs after, per user
- Sensitive object access lists, before vs after
- SoD compliance status against the migrated model
- Orphaned and unused roles remaining
- Outstanding legacy objects not yet cleaned up
- Full statement log of everything the migration executed

**Governance Problems It Solves:**
- **"Done" is asserted, not proven.** A validation percentage backed by named checks is defensible in a way a status update is not.
- **Regressions surface weeks later.** Access-stability comparison catches them at handover, while the migration context is still fresh.
- **New model, old habits.** Handing over to the RBAC drift detection loop means the migrated model is monitored from the moment it lands, rather than beginning to decay immediately.
- **Audit questions arrive months later.** Assessment baseline, mappings, plan, dry run, approvals, execution log, and validation results are retained together against the plan.

**Automation Level:** Fully automated validation; sign-off is human

**Related:** Monitoring page (RBAC drift detection, periodic review reporting)

---

## Cross-Cutting Concerns

### Reversibility
Every stage is designed to be undone or repeated:
- Assessment is read-only and re-runnable
- Normalisation mappings are editable until execution
- Plans are re-generatable, with diffs against the prior version
- Phases roll back to declared rollback points
- Cleanup is reversible until the final drop

### Auditability
Everything attaches to the plan and is retained after completion: assessment baseline and findings, every mapping decision and its author, plan versions, dry-run results, approvals, statement-level execution log, and validation output.

### Multi-Provider Readiness
`source_system` and `target_system` are recorded per plan. Assessment scopes, validation checks, and the phase model are expressed in provider-neutral terms, with platform specifics confined to the provider gateway. Snowflake ships first; adding a platform means adding a gateway, not reworking the workflow. This also makes cross-platform migration (one provider to another) a natural extension rather than a rewrite.

### Migration During Business Hours
Phases are small and reversible precisely so migration does not require a total freeze. Manual changes made during the migration window are detected and reported rather than silently overwritten.

---

## Implementation Paths

### Path 1: Greenfield Environment
Migration Studio is not required. Use the RBAC page and Governance Templates to build the model directly, and Monitoring to keep it honest.

### Path 2: Legacy Snowflake Environment
1. **Assess** — full read-only scan, triage findings, identify owners
2. **Normalize** — map every legacy role to Adopt / Merge / Split / Retire / Exclude
3. **Plan & Dry Run** — generate phases, run validation, produce the access-impact report
4. **Approve** — business owner signs off against dry-run evidence
5. **Execute** — one phase at a time, across as many windows as needed
6. **Validate** — re-run checks, compare before and after, sign off
7. **Clean up** — quarantine, drain, observe, revoke, drop
8. **Hand over** — enrol the migrated model in drift detection

### Path 3: Partial Migration
Bring one database or business area under management while the rest stays legacy. `Exclude` mappings and per-database phasing make a deliberately partial estate a supported outcome rather than an unfinished migration — the boundary is recorded, so the unmanaged remainder is not mistaken for drift.

---

## Related Features

- **RBAC System:** Defines the target model that migration converges on
- **Monitoring:** Receives the migrated model for ongoing drift detection and periodic review
- **SoD:** Separation-of-duties rules enforced against the planned state before execution
- **RLS & Data Governance:** Row access and masking policies assessed and migrated alongside roles
- **User Management:** User assignments remapped as part of normalisation and execution
- **Governance Guides & Templates:** Supplies the base and sector role templates migration targets
- **Health:** Confirms the platform prerequisites migration depends on

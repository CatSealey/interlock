# InterLock — Project Blueprint

**Prepared for:** InterWorks

**Prepared by:** Cat Sealey

**Date:** 01/07/2026

---

## 1. Table of Contents

1. **Table of Contents**
2. **Executive Summary & Business Rationality** — what InterLock is, why the data-tier governance problem exists, and why we should fund it
3. **Architecture & Development Standards (Engineering Deep-Dive)** — the move from prototype to a rigorous OOP/DDD model, SOLID enforcement, and code-quality guardrails
4. **Functional Matrix: Pilot Readiness vs. Production** — the acceptance bar for a pilot versus a full production release, per app phase
5. **The Production Feature Set** — the complete capability map: every workspace in the platform at its production destination
6. **Detailed Module Deep-Dive & Technical Reasoning** — RBAC orchestration & SoD modelling, operational health checks, evidentiary audit trails
7. **Technical Obstacles & Development Risks** — secrets management, minimum-permission connector ingestion, private cloud connectivity
8. **Future Cross-Platform Expansion** — porting the domain core to Databricks Unity Catalog and Microsoft Fabric
9. **Go-to-Market, Sales, & Revenue Operations** — CISO vs. CDO messaging, template library maintenance, incident management
10. **Strategic Summary** — timeline trajectory and next steps to prototype sign-off

---

## 2. Executive Summary & Business Rationality

### 2.1 The Core Premise

**InterLock is a data-tier governance control plane.** It centralises role design, row-level security, segregation-of-duties (SoD) controls, drift detection, and audit evidence for Snowflake in a single operator-facing application, with a durable metadata layer behind it. It is Snowflake-native today by design, and architected from day one so its domain core can be lifted onto Databricks (Unity Catalog) and Microsoft Fabric as the multi-platform SaaS follows.

**Why this product needs to exist.** Modern enterprise data platforms are fundamentally broken in three specific ways at the data tier:

1. **Role allocation is invisible and unowned.** Access in a mature Snowflake estate is the product of hundreds of roles, nested grants, and future grants accumulated across years of projects. No native console answers the questions an auditor or CISO actually asks: *who can effectively reach this data, through which inheritance chain, and who approved it?* Answering today means manual coordination across several system tables, tribal knowledge, and operationally expensive redeploy flows. Identity governance (IGA) tools stop at the application login; they do not model what a role can do *inside* the warehouse.

2. **Drift is the default state.** The role hierarchy that was designed is never the role hierarchy that is running. Emergency grants, departed engineers' bespoke access, and manual hotfixes accumulate silently. Because platforms offer no reconciliation primitive, teams either tolerate the drift (a security exposure) or periodically brute-force redeploy everything (an availability and correctness risk). InterLock replaces both with **idempotent reconciliation**: a declared control layer, continuous comparison against the live account, and a compliance score with itemised missing/rogue roles.

3. **Audit transparency is reconstructed, not recorded.** When a SOC 2 or GDPR audit lands, evidence of who had access, when it changed, and why is assembled retroactively from query history and email threads — weeks of senior engineering time per audit cycle. There is no tamper-evident, always-on record of governance decisions at the data tier.

InterLock's premise is that these three failures share one root cause — governance state lives only *implicitly* inside the platform — and one fix: an explicit, versioned, auditable control layer that the platform is continuously reconciled against. That is the product.

### 2.2 Business Justification

**Why invest.** Three converging pressures make this fundable now:

**1. Compliance is a recurring, priced pain.** SOC 2 Type II, GDPR, HIPAA, SOX, and PCI-DSS all require demonstrable access control and change evidence at the data tier. Every audit cycle without tooling burns senior DBA/platform-engineer time on evidence assembly, and every gap found is remediated under deadline pressure. InterLock converts that recurring cost into a subscription: audit-ready role registers, SoD exception logs with approvals, and exportable compliance documentation are first-class product outputs. Sector template libraries (Healthcare/HIPAA, Finance/SOX, Government, Manufacturing) let us sell vertical-ready compliance postures rather than a blank toolkit.

**2. Data-leak risk concentrates at the data tier.** The majority of cloud data exposure is not a perimeter breach; it is over-provisioned access that was never reviewed — dormant users with live credentials, ACCOUNTADMIN sprawl, unmonitored data shares, and roles that outlived their owners. InterLock's health checks (dormancy sweeping, privilege footprint, network perimeter, future-grant coverage) surface exactly this class of risk, and its remediation path (auto-revoke guardrails, offboarding with grace periods, break-glass exception workflows) closes it. For a CISO, this is measurable attack-surface reduction; for us, it is the demo that sells.

**3. It automates expensive specialist labour.** Role design, access reviews, offboarding, and drift cleanup are today performed by senior DBAs and platform engineers — scarce, costly, and error-prone at scale. InterLock automates the mechanical majority: template-driven role deployment, one-click reconciliation, scheduled dormancy sweeps, and expiration-driven auto-revocation. The customer ROI story is direct substitution of consulting/DBA hours with software.

**The commercial shape** (from our project plan and market analysis):

| Metric | Figure |
|---|---|
| Pricing tiers | Pilot $30k–42k (£23.6k–33.1k)/yr · Standard $54k–84k (£42.5k–66.1k)/yr · Enterprise $96k–180k (£75.6k–141.7k)/yr |
| Working base case | $60k (£47.2k) ARR per customer, ~70% gross margin |
| Build investment | ~22–27 weeks; $155k–437k (£122k–344k) depending on delivery model |
| Break-even | 2–4 customers on 3-year recovery at base ARR |
| 5-customer, 3-year ROI | ~44%–308% depending on cost scenario |

#### 2.2a Commercial Methodology

The figures above reflect the following methodology:

**Pricing rationale:** Tiers are anchored to governance risk reduction and audit time saved, not generic per-seat SaaS benchmarks. Pilot suits first production customers; Standard captures most teams; Enterprise serves multi-account or high-compliance environments.

**Build investment:** Based on FTE-week engineering costs ($1,850 low to $3,470 high) for 9 delivery phases (discovery, connectors, RBAC/SoD engine, RLS templates, UI, integrations, QA, pilot, production readiness), plus infrastructure ($6k–35k), marketing/sales enablement ($20k–80k), and professional services ($10k–50k). Manual delivery is baseline; AI-assisted reduces engineering effort by ~24% and timeline by 4–5 weeks, though tooling costs ($5k–40k) can offset labour savings in high-cost scenarios.

**Break-even and ROI:** Using base case of $60k (£47.2k) ARR per customer and 70% gross margin:
- 3-year model: (customers × ARR × margin × 3 years) minus build cost
- At 2–4 customers over 3 years, the project recovers initial investment
- At 5 customers over 3 years: $630k (£497.4k) gross profit yields 44%–308% ROI depending on cost case
- Support cost: approximately $19.2k (£15.2k) annually per standard customer; fixed platform maintenance of $70.8k–£271.2k (£55.9k–£214.2k) per year covers product engineering, on-call coverage, and hosting across all customers

**Competitive position.** The adjacent space is crowded (Immuta, Privacera, Satori for policy abstraction; SailPoint/Saviynt for identity; Pathlock for access GRC; Alation/Collibra for catalogues), but no incumbent occupies the intersection InterLock targets: **SoD conflict modelling + operational health checks + migration tooling + write-back remediation, natively inside the data platform.** Incumbents observe and catalogue; InterLock reconciles and remediates. Our lighter, pilot-first commercial motion also undercuts the heavyweight enterprise procurement those platforms require. The moat deepens with every sector compliance template and every platform adapter we ship.

**From prototype to platform.** The repository today validates the product thesis end-to-end: a complete governance surface across fourteen workspaces, a live execution path into Snowflake, and a domain architecture built to carry everything on this roadmap. Section 4 defines the pilot and production bars this blueprint funds; Section 5 maps the full production feature set; the companion *Engineering Gap Analysis* gives the engineering squad the itemised path between here and there.

---

## 3. Architecture & Development Standards (Engineering Deep-Dive)

### 3.1 Design Patterns: From Prototype Mode to OOP + Domain-Driven Design

A prototype optimises for demonstration speed: logic in page scripts, state wherever convenient, one path that works. That mode found our product shape; it cannot carry a multi-tenant, multi-platform commercial product. Every future requirement on our roadmap — durable persistence, a second platform (Databricks), automated remediation with approval gates, SOC 2 certification of our own product — demands that business logic be isolated, testable, and independent of both the UI framework and the target platform. That is what the DDD layout delivers, and it is already in place:

```
pages/                  → thin Streamlit entry points (routing + layout only)
src/presentation/       → page-level components (StreamlitComponent base class)
src/ui/components/      → fine-grained reusable UI (forms, tables, renderers, transformers)
src/application/        → use cases + ApplicationContainer (dependency injection)
src/domain/             → the product: models, services, validators — and contracts/
src/infrastructure/     → repositories, Snowflake client, execution gateways, audit logger
```

**The dependency rule is absolute: dependencies point inward.** `src/domain` imports nothing from Streamlit, Snowflake, or `src/infrastructure`. It defines its needs as **contracts** — `typing.Protocol` interfaces in `src/domain/contracts/` (12 modules covering RBAC, RLS, SoD, users, auth/network, governance, health checks, integrations, migration, monitoring, templates). Infrastructure implements those contracts; the `ApplicationContainer` (`src/application/container.py`) wires ~25 repositories, 11 validators, ~17 domain services, and ~20 use cases together at the composition root. No domain service constructs its own dependencies.

Supporting patterns already enforced in the codebase:

- **Repository pattern** — `BaseRepository[T]` provides generic CRUD against an abstract `StateStore`; each domain repository implements only serialization (`_to_dict`/`_from_dict`) and identity.
- **Gateway pattern for platform execution** — `RBACExecutionGateway` is the contract; `SnowflakeRBACExecutor` is the real implementation issuing `CREATE ROLE`/`GRANT`/`REVOKE` DDL; `MockRBACExecutor` is the no-op stand-in. The container selects one at runtime. This single seam is what will make Databricks and Fabric adapters possible without touching domain logic.
- **Result-type error handling** — services return `Result[T]` (`.ok()`/`.fail()`) rather than raising across layer boundaries, so failure paths are explicit, typed, and renderable by the UI without try/except sprawl.
- **Immutable DTOs** — `@dataclass(frozen=True)` transfer objects at every layer boundary; no shared mutable state between layers.
- **Mock mode as a first-class citizen** — the entire application runs without a Snowflake connection (`MOCK_SNOWFLAKE=true` or automatic fallback), which is what makes demos, CI, and offline development cheap.

### 3.2 SOLID Principles: Concrete Enforcement

SOLID is not aspiration here; each principle maps to a named mechanism in the codebase and a review rule going forward.

- **Single Responsibility.** Each governance domain is a self-contained module with services, validators, and models split apart — e.g. RBAC alone separates `hierarchy_visualization.py`, `reconciliation.py`, `offboarding.py`, `expiration_service.py`, and `template_service.py`. Pages render; use cases orchestrate; services decide; repositories persist. *Review rule: a class that both decides and persists is rejected.*

- **Open/Closed.** New capability arrives by adding implementations, not editing core. New sector governance templates (Healthcare, Finance, Manufacturing, Government) are added as `template_definitions.py` entries consumed by an unchanged `TemplateService`; new health checks are new validator classes behind the same violation model. *Review rule: a feature PR that modifies an existing service's control flow rather than extending a registration point needs an architectural justification.*

- **Liskov Substitution.** `MockRBACExecutor` and `SnowflakeRBACExecutor` are interchangeable behind `RBACExecutionGateway` — the entire application, including tests and demos, runs identically against either. Every `BaseRepository[T]` subclass honors the same CRUD semantics. *Review rule: no `isinstance` checks against concrete infrastructure types in domain or application code.*

- **Interface Segregation.** Contracts are narrow and per-concern: `RoleRepository` and `RoleBindingRepository` are separate Protocols rather than one god-interface; `AuditLogger`, `Validator[T]`, and `Gateway` are each minimal. Consumers depend only on the methods they use — which is precisely what keeps mocks small and tests honest.

- **Dependency Inversion — the flagship case.** All repositories persist through an abstract `StateStore`. The current session-backed implementation served the prototype; the production implementation is a durable engine (Snowflake control tables in the Native App deployment; PostgreSQL in the hosted SaaS deployment) registered in one place — the `ApplicationContainer` — with **zero changes to any domain service, use case, or page.** The same inversion already governs execution (`RBACExecutionGateway`) and will govern platform expansion (Section 8). This is the architectural decision that makes the entire production roadmap a series of contained infrastructure tasks rather than rewrites.

### 3.3 Code Quality Guardrails

The codebase is heavily annotated (generics, Protocols, TypeVars, frozen dataclasses); our standards program locks that intent in with tooling, so the codebase stays enterprise-grade as the team scales:

**Static type-checking.** Pyright is the primary checker, ratcheted to `strict` module-by-module starting where correctness is existential — `src/domain/contracts/`, `src/domain/`, then `src/application/` — so new code is born strict while remaining modules are brought up on a schedule. All downgraded diagnostics return to error severity within the strict perimeter, and CI gates every merge on a clean Pyright run. (Mypy may run in CI as a second opinion, but one tool owns the gate.)

**Linting, formatting, and hygiene.** Ruff serves as both linter and formatter with a committed `pyproject.toml`, enforced via pre-commit hooks and CI. Dev/test dependencies are pinned into a separate, locked requirements set.

**Testing standards.** The test architecture — `tests/unit` (models, services, use cases, adapters), `tests/integration`, `tests/feature`, call-recording mocks (`BaseMock`), and fluent fixture builders (`RLSPolicyBuilder`) — is the template every domain follows: every domain service ships with unit tests against mocked contracts, coverage is measured in CI with a ratcheting floor, and any module touched by a PR must not decrease coverage.

**Auto-generated documentation.** Docstrings (Google style) are mandatory on all public contracts, services, and use cases, enforced by Ruff's pydocstyle rules. From there, **mkdocs + mkdocstrings** builds an API reference straight from the code on every merge — the Protocol contracts in `src/domain/contracts/` effectively self-document the system's seams, which is exactly the artifact enterprise security reviewers and future platform-adapter authors need. The in-app Knowledge Base continues to serve operators; mkdocs serves engineers and procurement.

**Why this matters commercially:** we are selling a governance and audit product. Our own engineering discipline — typed contracts, immutable audit logging, CI-enforced quality gates — is part of the security questionnaire answer. The codebase must survive the same scrutiny we help customers survive.

---

## 4. Functional Matrix: Pilot Readiness vs. Production

The matrix below defines the acceptance bar for two distinct milestones. **Pilot** means: deployable into a design partner's Snowflake account, delivering real findings and real (supervised) remediation. **Full Production** means: multi-tenant commercial SaaS with automation a customer can leave running unattended. (The engineering-level readiness assessment per capability lives in the companion *Engineering Gap Analysis*.)

| App Phase | ✅ **Pilot** | 🏭 **Full Production** |
|---|---|---|
| **Core Platform** | Landing **onboarding wizard** validating a real connection end-to-end: credentials → GOVERNANCE_DB/CONTROL_LAYER creation → control-table bootstrap → permission verification, with actionable failure messages. Single-account, single-team use. Durable persistence of governance state in the control layer. | Full **multi-tenant workspace routing**: tenant isolation at data and session level, per-tenant durable persistence (PostgreSQL management plane or per-account Native App), SSO into InterLock itself, workspace-level RBAC *on the app*, subscription/entitlement enforcement, zero-downtime upgrades. |
| **Access Governance** | **RBAC visualization tree and role registers** from live account data: interactive hierarchy diagram, role register with ownership, template-driven role deployment (base + sector roles), drift report comparing declared vs. actual roles with a compliance score, and operator-approved create/grant/revoke execution. | **Automated remediation**: scheduled reconciliation sweeps, policy-driven auto-revocation of rogue grants with approval workflows and rollback, expiration-driven access (auto-revoke past end date), full closed loop from detection → ticket → approved fix → verified state, all evidenced in the audit trail. |
| **Data Protection** | **RLS planning and SoD conflict-rules matrix**: row-access and masking policies designed in-app with generated SQL for reviewed execution; SoD constraint matrix with a violation scanner that detects **direct and indirect (inherited) conflicts**; break-glass exceptions recorded with owner, justification, and expiry. | **Automated break-glass revocation pipelines**: RLS/CLS policies deployed and verified by the app; continuous SoD scanning on live grant data; break-glass access that provisions temporary elevated roles and **auto-revokes on expiry without human action**; tag-based masking rolled out at scale; policy coverage dashboards fed by live metadata. |
| **User Management & Networks** | **Manual provisioning/offboarding dashboards** driving real changes: 5 user types provisioned through operator action, role assignment, **offboarding with grace periods** (immediate or scheduled revoke), authentication & network policy definitions with generated DDL, credential inventory (key pairs, PATs). | **Automated IdP-driven lifecycle**: SCIM provisioning/deprovisioning from Okta/Entra so joiner-mover-leaver flows never touch the dashboard; SAML/OAuth federation managed by the app; **network rule webhooks** reacting to IdP and security events (e.g. auto-apply network policy on offboarding); partner-access lifecycle automation; integration health monitoring with alerting. |

**Reading the matrix strategically:** the pilot column is dominated by *one* engineering theme — standing up the durable control layer and routing every module through the execution seam the architecture already provides. That is contained, funded work, not invention. The production column is dominated by *automation and tenancy* — the subscription-justifying capabilities that Sections 6–8 detail and sequence. The distance between the columns is the business plan.

---

## 5. The Production Feature Set

The matrix above defines the bar for four flagship phases; this section maps the **complete** platform — all fourteen workspaces that ship in the production release, described at their production destination. Together they make InterLock a governance *operating system* for the data tier, not a point tool: everything an operator, a data owner, a security reviewer, and an auditor needs lives in one application with one audit trail.

### 5.1 Platform Core & Onboarding

- **Home & Setup Wizard** — a guided, four-stage onboarding that takes a fresh account to governed in minutes: connection validation → governance database and schema creation → control-table bootstrap → permission verification, each stage with clear pass/fail status and remediation guidance. Beyond setup, Home is the feature navigation hub; in production it becomes the tenant's workspace landing with role-aware routing.
- **Settings & Administration** — per-deployment control over which pages and tabs are exposed (so a Finance-sector customer sees a Finance-shaped product), plus workspace configuration. Production adds app-level RBAC on InterLock itself (System Admin / Governance Admin / Analyst / Viewer) and subscription entitlement enforcement.
- **Knowledge Base** — embedded, searchable governance documentation, how-to guides, and best-practice references, versioned with the application so operator guidance always matches shipped behavior. Governance products are adopted or abandoned on operator confidence; the Knowledge Base is that confidence, in-product.

### 5.2 Access Governance

- **RBAC Orchestration** — the flagship workspace, six tabs deep: **Quick-Start Templates** (deploy a complete base + sector role architecture in one action), **Lifecycle Provisioning**, an interactive **Role Status** with depth and coverage analytics, a **Role Mutation Studio** for safe hierarchy changes, **Reconciliation & Drift** with compliance scoring and one-click remediation, and **Auto-Revoke & Guardrails** (expiration-driven access, circular-dependency prevention). This is where declared governance meets the live account.
- **Governance Templates** — the content library that makes InterLock vertical-ready: versioned template packs, **Sector Guidance** for Healthcare (HIPAA), Finance (SOX), Manufacturing/Retail, and Government, **Access Review** campaigns, the **Role Register**, **Change Requests** and **Bespoke Approval** workflows, **Compliance Documentation** packs, best practices, training material, and its own audit trail. In production this library is a maintained product asset with quarterly regulatory refresh (Section 9.2).

### 5.3 Data Protection

- **RLS & CLS Planner** — row access policies, column masking policies, and **tag-based dynamic data masking** designed in one studio, with **Policy Preview** (generated SQL, reviewable before anything touches the platform) and a **Coverage Dashboard** showing exactly which sensitive objects are protected and which are not. Production deploys and verifies policies directly and keeps coverage live against real metadata.
- **SoD Workspace** — the conflict-rules **matrix** (pairwise mutual-exclusion, temporal, and functional constraints with severity), the **Violation Scanner** with direct *and* indirect inheritance analysis (Section 6.1), **Break-Glass Exceptions** with dual-signer approval and hard expiry, and the **Exception Audit** that makes every override defensible.

### 5.4 Identity, Users & Perimeter

- **User Management** — provisioning across five user types, role assignment, **offboarding with grace periods** (immediate or scheduled revocation), authentication policy assignment, network policy assignment, credential lifecycle (key pairs, personal access tokens, SCIM), and **partner access** management for external collaborators — the full joiner-mover-leaver surface.
- **Auth & Network Security** — four authentication policy types and five network policy types designed and validated in-app, **security context testing** (verify what a given principal can actually do before it matters), and a **Compliance & MFA** posture view mapped to SOC 2 / HIPAA / PCI-DSS / GDPR frameworks.

### 5.5 Operational Assurance

- **Health Checks** — the six-family scan suite (Dormancy Sweeper, Privilege Footprint, Future Grants, Network Perimeter, Resource Auditor, and the composite **Health Dashboard**) that converts platform telemetry into severity-ranked findings and a single trendable health score — the module that pays for the product (Section 6.2).
- **Monitoring** — the always-on operational console, ten tabs: RBAC drift, task monitoring, alert monitoring, data-ingestion freshness, **Trust Center** integration, access history, login history, notification routing, configuration, and an executive dashboard. Production runs these as scheduled sweeps with alerting rather than on-demand views.

### 5.6 Ecosystem & Integrations

- **Integrations** — InterLock meets the enterprise where it already works: **notifications** to Slack, Teams, and email; **data-tool** connections (dbt, Tableau, Matillion, Looker); **identity providers** (Microsoft Entra, Okta, SAML, SCIM) powering the automated lifecycle of Section 4's production column; **custom webhooks** for event-driven workflows; a **credentials vault** with rotation and expiry alerting; keys & certificates management; network rules; integration testing; and a dedicated integration audit log.
- **Data Governance** — the **Asset Catalogue**, **Data Lineage** visualisation, **Quality Metrics**, and **Sensitivity Labels** that connect access governance to the data it governs — so a reviewer sees not just *who can reach this table* but *what that table contains and how sensitive it is*.

### 5.7 Adoption & Migration

- **Migration Studio** — the workspace that wins brownfield deals: **Assessment** of an existing estate, **Import & Normalise** of legacy role structures, **Plan & Dry-Run** with full preview, **Staged Execution** through the governed gateway, **Cleanup**, **Sector-Specific** migration paths, and **Post-Migration** validation. Most competitors assume a green field; most customers don't have one. Migration Studio turns the hardest sales objection — "we already have years of role sprawl" — into the entry point.

**The production definition, in one sentence:** every workspace above, running on durable multi-tenant persistence, executing through governed gateways, swept on schedules rather than clicks, and evidenced end-to-end in the tamper-proof audit trail of Section 6.3.

---

## 6. Detailed Module Deep-Dive & Technical Reasoning

This section explains *how* the three flagship capability areas work mechanically and *why* they are engineered the way they are, per our specification (`Technical-Functional-Specification-v2.md`).

### 6.1 RBAC Orchestration & SoD Modelling

**The mathematical necessity of indirect inheritance detection.** Snowflake role grants form a directed acyclic graph: roles are granted to roles, which are granted to roles, which are granted to users. A user's *effective* privilege set is therefore not their direct grants — it is the union of every role **reachable** from their direct grants through the transitive closure of the hierarchy. This has a hard consequence for Segregation of Duties: a pairwise conflict rule ("no one may hold both `PAYMENT_APPROVER` and `PAYMENT_EXECUTOR`") checked only against *direct* assignments is systematically blind. A user granted `FINANCE_LEAD`, which inherits `PAYMENT_APPROVER` three levels down, while separately holding a role that inherits `PAYMENT_EXECUTOR`, is in violation — and no direct-assignment check will ever see it. As hierarchies deepen, the number of inheritance paths grows combinatorially, which is exactly why manual review fails in mature accounts and why the product exposes "Include Indirect Inheritance Analysis" as a first-class scan option. Formally: a user *u* violates constraint (A, B) **iff both A ∈ Reach(u) and B ∈ Reach(u)** — and computing Reach(u) requires graph traversal (DFS/BFS per principal, or a maintained transitive closure), not a table lookup. This is not an enhancement; it is the difference between an SoD product and an SoD checkbox.

The machinery composes from parts the platform already exercises elsewhere. The **reconciliation engine** computes drift by set algebra against live account state — `missing = declared − actual`, `rogue = actual − declared`, `aligned = declared ∩ actual`, with a **compliance score** derived from the alignment ratio — so an operator gets a single trendable number and an itemized work list in one scan. **Cycle prevention** runs twice by design: once in the hierarchy visualizer (reporting), and once as a pre-grant guardrail inside the execution gateway, so an invalid hierarchy can never be created through the app. The **violation scanner** extends the same graph machinery: it materializes each principal's reachable role set by traversing the hierarchy the RBAC module already constructs, evaluates every enabled constraint pair against that closure, and files violations with full inheritance-path evidence — a reviewer sees not just "user X violates rule 7" but the exact grant chain that produced the conflict, which is what makes remediation a ten-minute task instead of an investigation.

**Dual-signer workflow rule validation.** Break-glass exceptions are where SoD programs die in practice: the emergency override becomes permanent, and the person who needed the access is the person who approved it. Our control design closes both holes structurally. Every exception requires **two distinct signers — a business owner and a compliance officer** — plus a business justification and a **hard expiration date**, with status `PENDING` until both approvals land. The validation rules are deliberately mechanical: requester ≠ approver, the two signers must differ, no expiry means no exception. This is the anti-collusion property SOX and SOC 2 auditors look for, encoded as a workflow invariant rather than a policy document. Paired with expiration-driven auto-revocation, the exception lifecycle becomes: **justified → dually approved → time-boxed → automatically revoked → permanently evidenced.**

### 6.2 Operational Health Checks: Instant Financial ROI

Health checks are the module that pays for the product in the first demo, because each finding converts directly into either avoided spend or avoided breach cost:

- **Dormancy Sweeper** (users inactive 90+ days, roles unused 180+ days — thresholds configurable and validated for consistency, e.g. dormant must exceed inactive). Every dormant user is a live credential with no owner watching it — simultaneously an attack-surface reduction and, in seat-licensed downstream tools, a hard licence saving. Orphaned roles are governance debt that makes every future audit slower.
- **Unconfigured Future Grants.** When a schema has no future grants configured, every newly created object lands with whatever default exposure the platform gives it — the spec's own warning text is blunt: *"STAGING schema: No future grants configured. New objects will be public!"* This check catches tomorrow's data leak before the object exists. It is the cheapest catastrophic-risk control in the product.
- **Resource/Warehouse Auditor.** Findings are denominated in money by design: each resource finding carries `current_size`, `recommended_size`, `monthly_cost`, `estimated_savings`, and an `efficiency_score` — classifying warehouses as oversized, inefficient, or wasteful. A client whose first scan finds three over-provisioned warehouses has an ROI number for the renewal conversation before week one ends.
- **Privilege Footprint** (ACCOUNTADMIN count against a configurable limit, default 4; high-impact privilege proliferation) and **Network Perimeter** (exposed data shares, permissive network policies, PII in shares) round out the sweep — both are the findings CISOs screenshot for board decks.

Findings roll up into a composite **health score**: start at 100, subtract 25 per critical, 15 per high, 5 per medium, 2 per low, floored at zero — a single trendable number for executive reporting, with the itemized violations underneath for engineers. Each sweeper draws on the platform's own usage telemetry — `LOGIN_HISTORY` for dormancy, `GRANTS_TO_ROLES` for privilege analysis, `WAREHOUSE_METERING_HISTORY` for spend — through the minimum-permission connector (Section 7.2), and in production every scan is scheduled, trended, and exportable, so the health score becomes a governance KPI a customer reports upward, quarter after quarter.

### 6.3 Evidentiary Audit Trails: The `APP_AUDIT_TRAIL` Framework

Every domain service in InterLock already logs every privileged action — who, what, target, details, outcome — through the `AuditLogger` contract. The production framework elevates that operational logging into **evidentiary infrastructure**, because the standard an auditor applies is simple: evidence that can be edited is not evidence. Four pillars deliver it:

1. **One canonical schema.** A single `APP_AUDIT_TRAIL` definition, owned in one place, carrying: monotonic sequence number, timestamp, actor, action, entity type/id, **before-state and after-state**, business reason, and outcome. Before/after capture is what turns a log line into evidence — an auditor can reconstruct any historical access decision without touching query history.
2. **Append-only enforcement at the platform layer.** The application role holds **INSERT only** on the audit table; correction happens by compensating entry, never mutation. History cannot be rewritten even by a compromised application — a one-line privilege design with outsized evidentiary value.
3. **Tamper-evidence via hash chaining.** Each row stores `row_hash = SHA-256(previous_row_hash ‖ canonical_payload)`. Any modification, deletion, or truncation breaks the chain at the point of tampering and is detectable by a linear verification pass; periodic anchoring of the head hash to an external store (or a signed export) closes the "rewrite everything" loophole. Combined with sequence numbers, this converts the audit table from "a log we keep" into "evidence we can defend."
4. **Retention and write-through.** One-year retention at pilot, **seven years in production** per the spec. Because every domain service already logs through the `AuditLogger` Protocol, the entire capability lands as one infrastructure implementation registered in the container — not one domain service changes. This is Section 3's Dependency Inversion argument paying out in the module where it matters most: the audit trail a customer's auditor will interrogate.

---

## 7. Technical Obstacles & Development Risks

Three engineering challenges stand between here and a security review we pass on the first attempt. Each is named with the required pattern and its enforcement mechanism — because a governance product's own security posture is part of the product.

### 7.1 Secure Secrets Management

Secrets are the first question every enterprise security reviewer asks, and our answer differs by deployment model — by design:

- **Native App (primary motion):** the strongest answer is architectural — the app authenticates via `get_active_session()` inside the customer's account and **holds no credentials at all**. No secrets to store is the best secrets management there is; this is a headline procurement answer, and we protect it by never introducing credentialed side-channels into the Native App path.
- **Hosted SaaS:** per-tenant secrets in **AWS Secrets Manager or HashiCorp Vault**, keyed `snowflake/{tenant_id}`, with 90-day automated rotation, envelope encryption at rest, and per-tenant service accounts. Application code receives short-lived handles, never raw values, and no secret ever lives in code, configuration files, or session state.
- **Integration secrets** (Slack tokens, IdP client secrets, webhooks): a real credentials vault — actual encryption via platform KMS or Snowflake `SECRET` objects, automated rotation with expiry alerting, and access logging on every read.

**Enforcement:** secret-scanning in CI (no credential ever committed), a lint rule barring secrets in session state, and the security-requirements ratchet from the spec — Vault at pilot, managed secrets with SOC 2 Type II evidence in production.

### 7.2 Minimum-Permission Connector & Ingestion Scalability

The connector is our largest trust ask — we are requesting read access to a customer's security metadata — so the permission model must be defensibly minimal and the ingestion must scale to enterprise estates.

**Minimum permission, two flavors.** The Native App manifest uses granular `reference_bindings` — `account_metadata` (read `ACCOUNT_USAGE` for drift/health) and `governance_admin_role` (execute approved governance DDL) — each individually approved by the customer through Snowflake's own dialogs; the design explicitly rejects broad `GRANT ALL ON SNOWFLAKE.ACCOUNT_USAGE`. The connector path mirrors it: a read-only service role with `USAGE` on account plus `SELECT` on exactly `GRANTS_TO_ROLES`, `ACCESS_HISTORY`, and `QUERY_HISTORY`. Either way, the security questionnaire answer is one sentence: *we read named views and execute only what you approved.*

**Scalability engineering:** `ACCOUNT_USAGE` views carry up to ~3 hours of latency — the Monitoring workspace surfaces data freshness honestly rather than pretending real-time. Enterprise estates reach the spec's production target of 100,000s of roles and audit events, which mandates **incremental delta ingestion** rather than full re-scans, async job queuing for heavy sweeps (the <10-second health-scan target depends on it), cached role-hierarchy reads, and pagination throughout. Long-running scans belong to the service/API layer on the architecture roadmap, not to interactive sessions.

**A ship criterion in the same subsystem:** every statement the execution gateway generates passes strict identifier validation and safe quoting before it reaches a customer account. A governance tool's write path is injection-proof by construction — this is a hardening gate on the pilot line, not a preference.

### 7.3 Routing Inbound Private Cloud Connections Safely

Enterprise security teams increasingly refuse SaaS that reaches their data platform over the public internet — private connectivity is a procurement gate, not a nice-to-have. Our strategy leads with the deployment model that dissolves the problem: the **Native App requires no inbound connection at all** — the app runs inside the customer's Snowflake account, data never leaves, and Snowflake itself distributes updates. For the hosted SaaS, the answer sequences: TLS 1.3, WAF, per-tenant rate limiting, and strict tenant validation at pilot; **AWS PrivateLink / Azure Private Link endpoints as an Enterprise-tier feature** on the production roadmap, priced accordingly. The choice of first commercial motion therefore carries an engineering consequence — it determines whether private-networking work lands before or after first revenue — and this blueprint recommends **Native-App-first** explicitly because it converts our hardest security questions into our strongest answers.

*(The engineering-level risk register, including the itemised hardening backlog behind these three areas, lives in the companion `Engineering-Gap-Analysis.md`.)*

---

## 8. Future Cross-Platform Expansion

### 8.1 The Architectural Bet, Restated

InterLock's multi-platform future is not a rewrite plan; it is the payoff of decisions already made. The domain layer imports nothing from Snowflake. Every platform touchpoint flows through contracts — `SnowflakeGateway`, `RBACExecutionGateway` — implemented in infrastructure and selected in the container. We have already proven the seam works: the entire application, tests included, runs identically against `SnowflakeRBACExecutor` and `MockRBACExecutor`. A Databricks adapter is, architecturally, a third implementation of an interface that already has two.

### 8.2 The Canonical Governance Model

Our platform-expansion design normalises every target platform into six canonical entities, which the rule engine, UI, and domain services operate on exclusively:

**Principal** (user / group / service identity) · **Role** (grantable privilege container) · **Object** (database → schema → table/view → column) · **Privilege** (SELECT, INSERT, USAGE, OWNERSHIP…) · **Policy** (row/column protection artifact) · **Event** (audit entry)

Per-platform **adapters** own the translation: authenticate → fetch metadata → normalise to canonical form → deliver to the analysis layer, with incremental delta support and mapping tables for privilege semantics (e.g., a BigQuery IAM `roles/bigquery.dataViewer` binding normalises to canonical `SELECT` at dataset scope). Crucially, the SoD reachability engine of Section 6.1 operates on the canonical role graph — build the indirect-inheritance mathematics once, and it prices conflicts on every platform we ever add.

### 8.3 Target Platform Mapping

| Canonical concept | Snowflake (today) | Databricks Unity Catalog | Microsoft Fabric |
|---|---|---|---|
| Role/privilege container | Roles (DAG via role grants) | Groups + grants on securables | Workspace roles + item permissions |
| Object hierarchy | Account → DB → Schema → Table | Metastore → Catalog → Schema → Table | Tenant → Workspace → Item / OneLake path |
| Row/column protection | Row access + masking policies | Row filters + column masks | Semantic-model RLS; OneLake security |
| Metadata source | `ACCOUNT_USAGE`, `ACCESS_HISTORY` | `system.information_schema`, `system.access.audit` | Admin/Graph APIs, Purview audit |
| Write-back execution | `SnowflakeRBACExecutor` (DDL) | SQL `GRANT`/`REVOKE` via Unity Catalog | REST APIs / Fabric CLI |

### 8.4 Sequencing (6–9 Months Post-MVP)

1. **Extract the Snowflake canonicaliser.** Refactor existing ingestion behind the canonical model with zero domain-service changes — this phase *is* the proof that the abstraction holds, and it hardens the Snowflake product simultaneously.
2. **Databricks Unity Catalog adapter.** Metadata ingestion → canonical mapping → read-only governance analysis (drift, SoD, health) → gated write-back. Validated against synthetic estates with known planted violations and golden-output fixtures; one design-partner pilot.
3. **Microsoft Fabric adapter,** same pattern, acknowledging its API-driven (not SQL-DDL) execution path — which the Gateway abstraction absorbs by design.
4. **Cross-platform rule harmonisation:** one SoD constraint set evaluated across platforms; the header demo becomes *"this user violates your payment-approval SoD across Snowflake AND Databricks"* — a finding no single-platform tool can produce, and the moment InterLock's category changes from tool to platform.

**Two guardrails:** platform concepts must never leak inward (a PR putting "Unity Catalog" in `src/domain` outside an adapter contract is rejected on review), and we resist lowest-common-denominator flattening — the canonical model carries platform-specific extension fields so Snowflake depth is never sacrificed for portability.

---

## 9. Go-to-Market, Sales, & Revenue Operations

### 9.1 Marketing & Sales Hooks: CISO vs. CDO

One product, two buyers, two fears — the message must be tuned per audience because their risk registers differ.

**To the CISO, sell invisible attack surface and defensible evidence.** The hook: *"You have dormant credentials, ACCOUNTADMIN sprawl, and role drift in your data platform right now — and no tool on your current stack can see below the login."* IAM/IGA investments stop at authentication; InterLock governs what identities can *reach inside* the warehouse. The demo is the first health scan on their own account: dormant users with live credentials, schemas whose new objects default to public, admin counts over policy — each finding screenshot-ready for the board deck. The closer: break-glass access that expires *itself*, drift that reconciles continuously instead of annually, and a hash-chained audit trail their auditors can verify rather than trust. CISO value = measurable risk reduction + audit evidence that defends itself.

**To the CDO, sell governance velocity — control as an enabler, not a brake.** The hook: *"Your governance backlog is rationing your data strategy. Every role request, access review, and offboarding your platform team hand-crafts is analytics your business isn't doing."* InterLock templates the role architecture (sector packs for Healthcare/HIPAA, Finance/SOX, Government, Manufacturing), automates joiner-mover-leaver mechanics, and gives data owners self-service visibility into who can reach their data — so democratization stops being a compliance gamble. The metric that lands: the spec's target of **50% reduction in governance administration time**, plus audit preparation measured in hours of export rather than weeks of archaeology. CDO value = faster safe access + compliance posture as a shipped feature of the data platform.

**The motion** (from our market analysis): land with a scoped 1–3 week pilot ($30k–42k/£23.6k–33.1k tier) whose exit artifact is a quantified findings report — violations by severity, dormant-credential count, estimated warehouse savings, admin-hours baseline; convert to the standard annual subscription ($54k–84k/£42.5k–66.1k) with expansion into Enterprise multi-account. Sales cycle 60–120 days; the pilot findings report is the champion's internal business case, so productising that report *is* sales enablement. Two disciplines guard the motion: current-state claims and roadmap language stay strictly separated in every asset, and pilots stay productised so they never decay into bespoke consulting.

### 9.2 Continued Product Support & Operations

**Governance template & compliance rule libraries as maintained product assets.** Sector templates and SoD rule packs are living regulatory artifacts, not shipped-once content. The operating model: every template and rule pack is **versioned (semver) with changelogs**; a **quarterly regulatory review** per sector (HIPAA, SOX, GDPR, PCI-DSS, FedRAMP-track) drives updates, with out-of-band releases for material regulatory change; distribution rides the Native App update channel — patches auto-applied, minor versions opt-in, major versions manual with migration guides — so every customer's compliance content stays current without a services engagement. Because customers *apply* versioned templates rather than absorb silent edits, an auditor can always answer "which rule set were you enforcing in March?" A named library owner is appointed before the first paid pilot.

**Incident management & reliability.** Committed operational targets from the SaaS design: **99.9% uptime, <2s P95 page latency, <0.1% error rate, <24h MTTR**, zero data breaches, 100% audit-trail completeness. The stack behind them: a cross-tenant health service (connectivity, DB integrity, latency, error rate, licence state) with automated alerting; centralised logging (CloudWatch/DataDog-class); PagerDuty-class escalation; retry-with-backoff, circuit breakers, and graceful degradation on tenant connection failure; a categorised support portal (connection, performance, policy configuration, billing). For the Native App channel, the update pipeline itself carries SLOs: >99% install success, <15-minute time-to-first-deploy, 95% update adoption within 24 hours. Contractual SLAs by pricing tier are finalised as part of the launch checklist and gate first commercial signature.

---

## 10. Strategic Summary

InterLock exists because the modern data platform's greatest vulnerability is not the perimeter — it is the slow, silent decay of who-can-reach-what. Every enterprise running Snowflake today is accumulating role drift, dormant credentials, and unauditable access decisions faster than any human team can review them. We have built the control plane that makes that decay visible, reversible, and evidenced — and we have built it on an architecture deliberately shaped to outgrow its first platform.

**Where we stand.** A complete product surface across fourteen governance workspaces; a domain core that already executes real RBAC change against live Snowflake accounts through a clean gateway seam; sector compliance templates; a reconciliation engine; and a precisely scoped engineering path — held in the companion *Engineering Gap Analysis* — from prototype to pilot. That scoping is a strategic asset: we know exactly what to build, and none of it is invention. It is persistence, wiring, and hardening along seams the architecture already provides.

**The trajectory:**

1. **Now → Pilot-ready (next 1–2 quarters):** the durable control layer comes online; the SoD reachability engine and health-check telemetry go live against `ACCOUNT_USAGE`; the audit trail becomes append-only and hash-chained; the remaining executors wire through the existing gateway. One theme, one funded push.
2. **Design-partner pilots (1–3 weeks each):** two to three Snowflake accounts, exit-criteria findings reports, ROI quantified in dormant credentials, warehouse savings, and admin hours. Break-even economics require only 2–4 customers — the pilot cohort *is* the path to payback.
3. **Production & Marketplace:** multi-tenant hardening, tiered SLAs, SOC 2 evidence for our own product, Snowflake Marketplace listing — the Native App motion that turns our hardest security questions into our strongest procurement answers.
4. **The platform play (6–9 months post-MVP):** Databricks Unity Catalog, then Microsoft Fabric, on the canonical governance model — the moment InterLock stops being a Snowflake tool and becomes the cross-platform data-tier governance layer no incumbent currently occupies.

**To secure prototype sign-off, leadership is asked to approve five things:** (1) this blueprint as the shared definition of pilot versus production scope; (2) funding for the pilot-line engineering push itemised in the companion *Engineering Gap Analysis*; (3) Native-App-first as the initial commercial motion; (4) recruitment of two to three design partners against the pilot offer; and (5) the pre-pilot hardening gates — security review, secrets pattern, injection-safe execution path — as non-negotiable ship criteria.

The market has told us what it lacks: incumbents observe and catalogue, while access decays. InterLock reconciles and remediates. The architecture is sound, the path is scoped, the economics close at a handful of customers, and the expansion play is already load-bearing in the code. What remains is execution — and the plan for it is now in every reader's hands.

---

*End of Project Blueprint*

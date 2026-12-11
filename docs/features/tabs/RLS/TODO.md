# TODO: RLS & CLS

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 19/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [✓] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [✓] Define Pydantic request/response models for all 5 sub-tabs: RLS Governance, CLS Governance, Tag-Based DDM, Policy Review, and Coverage Dashboard.
  - [✓] Create control-schema declarations and typed repositories for local security metadata tracking (`RLS_POLICIES`, `CLS_POLICIES`, `TAG_BINDINGS`, `POLICY_REVIEWS`, `SECURITY_AUDIT_LOG`).
- [✓] **Core Expression Engine**
  - [✓] Build basic SQL parser/generator for standard Row-Level Security policy expressions (`EQUALS`, `IN SET`, `EXISTS IN ENTITLEMENTS`). *(structured expression builder added; AST parsing remains open)*
  - [✓] Build basic Column-Level Security masking functions (`FULL_REDACTION`, `PARTIAL_REDACTION`, `HASHING_SHA256`). *(typed masking expression builder added)*
- [✓] **Core API Endpoints (`/api/v1/security/...`)**
  - [✓] **RLS (`/rls`):** Retrieve RLS policies, fetch lookup/entitlement mapping schemas, and create/commit basic RLS rules.
  - [✓] **CLS (`/cls`):** List target table column sensitivity, fetch masking transformations library, and apply masking policy. *(policy, column, masking-rule, permission, and coverage endpoints are exposed)*
  - [✓] **Tag-Based DDM (`/ddm`):** Fetch taxonomy catalog, bind policy to tag key-value pairs, and list tagged assets.
  - [✓] **Policy Review (`/reviews`):** List pending review requests, submit policy drafts, and execute basic approval/rejection.
  - [✓] **Coverage Dashboard (`/dashboard`):** Return executive protection score and detected policy gap list.

### 2. Tab Shells & Core UI Components (React)
- [✓] **Tab Navigation Shell**
  - [✓] Construct primary navigation bar to switch between RLS, CLS, Tag-Based DDM, Policy Review, and Coverage Dashboard.
- [✓] **Sub-Tab 1: Row-Level Security (RLS) Builder UI**
  - [✓] Policy Navigator list and Policy Expression Builder form for visual rule creation.
  - [✓] Basic Entitlement & Lookup Manager grid for mapping user-to-attribute relationships.
- [✓] **Sub-Tab 2: Column-Level Security (CLS) Manager UI**
  - [✓] Target table column listing table showing data types, sensitivity tags, and policy status.
  - [✓] Masking Rule Configurator pane for selecting transformation types.
- [✓] **Sub-Tab 3: Tag-Based DDM Catalog UI**
  - [✓] Tag Taxonomy Catalog view listing tag keys (`GOV.CONFIDENTIALITY`, `GOV.PII_TYPE`) and allowed values.
  - [✓] Policy-to-Tag Binding form to bind masking logic to tags.
- [✓] **Sub-Tab 4: Policy Review Queue UI**
  - [✓] Pending Approval Queue grid showing request details, change types, and status badges.
  - [✓] Basic line-by-line SQL text diff display.
- [✓] **Sub-Tab 5: Coverage & Governance Dashboard UI**
  - [✓] Executive Governance Scorecard widget (Overall Score, Sensitive Column Coverage, RLS Protected Tables).
  - [✓] Unprotected Sensitive Assets list.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [✓] Implement Snowflake Native Adapter: *(typed deployment planning and injected execution are available)*
  - [✓] Generate standard RLS DDL (`CREATE OR REPLACE ROW ACCESS POLICY ...`, `ALTER TABLE ... ADD ROW ACCESS POLICY ...`).
  - [✓] Generate standard CLS DDL (`CREATE OR REPLACE MASKING POLICY ...`, `ALTER TABLE ... MODIFY COLUMN ... SET MASKING POLICY ...`).
  - [✓] Generate Tag DDL (`CREATE TAG ...`, tag masking-policy attachment).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [✓] Abstract RLS/CLS/DDM bindings behind a unified security engine adapter interface.
- [✓] **Databricks Unity Catalog Adapter:**
  - [✓] Implement `CREATE ROW FILTER` and `ALTER TABLE ... SET ROW FILTER` generation.
  - [✓] Implement `COLUMN MASK` syntax and tag bindings.
  - [✓] Parse system catalog view row payloads (`system.information_schema.column_masks`, `system.access.audit`).
- [✓] **PostgreSQL / Redshift Adapter:**
  - [✓] Implement Postgres Row Security DDL (`CREATE POLICY ... ON <table> USING (...)`, `ENABLE ROW LEVEL SECURITY`).
  - [✓] Implement custom view masking wrappers.

### 2. Sub-Tab 1: RLS Advanced Enhancements
- [✓] **"View As" Impersonation & Testing Sandbox:**
  - [✓] Build zero-risk dry-run query engine wrapper using supported expression evaluation.
  - [✓] Render side-by-side comparison UI: Unfiltered Admin View vs Filtered Target Persona View.
  - [✓] Implement Row Diff Counter (`Total Rows`, `Rows Visible`, `Filtered Out %`).
- [➔] **Performance & Query Impact Analyzer:**
  - [✓] Subquery and pattern-matching warning analyzer for policy expressions.
  - [➔] Deterministic latency/credit estimation is available; live query-plan metadata and micro-partition recommendations remain open.
- [✓] **Entitlement Cache & Lookup Health:**
  - [✓] Automated validation scanner for orphaned user IDs and direct circular references.
  - [✓] Support wrapping lookup tables in Materialized Views or Secure Views.

### 3. Sub-Tab 2: CLS Advanced Enhancements
- [✓] **Advanced Transformation Library:**
  - [✓] Add FPE token and differential-noise SQL expression generators.
  - [✓] Semi-structured JSON / `VARIANT` path masking (`OBJECT_INSERT(payload, 'ssn', 'MASKED')`).
- [➔] **Downstream Lineage & Impact Predictor:**
  - [➔] Dependency and breaking-change analysis is available for SQL text; live `ACCOUNT_USAGE.OBJECT_DEPENDENCIES` ingestion and AST parsing remain open.
  - [✓] Breaking Change Warning System alerts for `GROUP BY`, `JOIN`, and primary-key usage.
- [✓] **Conditional & Multi-Valued Masking:**
  - [✓] Conditional masking expression generation for multi-input conditions.
  - [✓] DataType preservation guardrail for supported scalar types.

### 4. Sub-Tab 3: Tag-Based DDM Advanced Enhancements
- [✓] **Automated Tag Discovery Engine:**
  - [✓] Regex & column name scanner matching patterns (`.*ssn.*`, `.*tax_id.*`, `.*email.*`, `.*credit_card.*`).
  - [✓] Sample row data profiling engine scanning contents against regex definitions.
- [✓] **Conflict Detection & Priority Matrix:**
  - [✓] Priority scoring engine assigning numeric weights to tags to resolve multi-tagged assets.
  - [✓] UI conflict override control highlighting competing tag policies.
- [➔] **Lineage & View Propagation Protection:**
  - [➔] Tag propagation and confirmation-guarded removal services are available; background daemon remains open.
  - [✓] Double-confirmation confirmation modal/API with high-severity audit logging.

### 5. Sub-Tab 4: Policy Review & Lifecycle Advanced Enhancements
- [➔] **Policy Lifecycle State Machine:**
  - [✓] Enforce strict state transitions for CLS policies through the domain service and API. *(CLS uses `PENDING_APPROVAL` and `DISABLED` as its terminal states; review lifecycle separately enforces approval/rejection and self-approval prevention)*
  - [✓] Direct execution disablement enforcement through the production execution guard API.
- [ ] **AST Validation & Advanced Diff Viewer:**
  - [➔] Structured SQL AST parsing and engine capability validation are live; full target-engine grammar validation remains open.
  - [✓] Structural text diff inspector for review SQL.
- [✓] **Multi-Stage Approval & Segregation of Duties (SoD):**
  - [✓] Configurable sensitivity-based approval counts and creator exclusion.
  - [✓] Strict SoD enforcement blocking review submitters from approving or rejecting their own requests.
- [➔] **Automated Attestation & Re-Certification:**
  - [✓] 14-day pre-expiration due-date analysis endpoint.
  - [➔] Explicit scheduler execution endpoint runs attestation and stale-draft scans; notification delivery/background registration remain open.
- [➔] **Break-Glass Emergency Tracker:**
  - [➔] Temporary policy bypass creation with mandatory ticket references and expiry timestamps is available; scheduler-driven auto-reversion remains open.

### 6. Sub-Tab 5: Coverage Dashboard & Audit Export Advanced Enhancements
- [➔] **Automated Gap & Exposure Scanner:**
  - [✓] On-demand scanner flags PII columns lacking masking, tables lacking RLS, and stale drafts.
  - [ ] Periodic scheduling requires a background job integration.
- [➔] **Engine Performance & Credit Analytics:**
  - [✓] Estimate latency and credit deltas from supplied baselines.
  - [ ] Live Snowflake query-history attribution remains open.
- [➔] **One-Click Auditor Compliance Report Pack:**
  - [✓] Framework-aware compliance pack generator for SOC2, HIPAA, GDPR, ISO27001, and PCI-DSS.
  - [✓] CSV export of policy rosters and review metadata; PDF packaging remains open.

---

## Phase 3: Testing & Quality Assurance

- [➔] **Backend Unit & Integration Tests (pytest)** *(unit + integration suites exist for RLS and CLS services/workflows)*
  - [➔] Test structured SQL AST parsing across policy dialects. *(parser tests exist; engine-specific grammar validation remains open)*
  - [✓] Test Segregation of Duties (SoD) enforcement blocking self-approval.
  - [✓] Test priority scoring algorithm for multi-tag conflict resolution.
  - [✓] Test Snowflake security DDL generation and identifier validation.
- [➔] **Frontend Component & Integration Tests (Vitest / React Testing Library)**
  - [✓] Test "View As" impersonation sandbox correctly renders side-by-side row diffs.
  - [ ] Test breaking change warning prompts when applying masking on join/group columns.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Full lifecycle flow from `DRAFT` policy creation $\rightarrow$ AST verification $\rightarrow$ Dual Approval $\rightarrow$ Deployment.
  - [ ] E2E Test: Emergency break-glass override activation and automated reversion timer verification.

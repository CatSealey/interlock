# Feature Completion (Snowflake reference platform)

This is designed to track the implementation, tests written and QA status of each fine grain feature that is and will be included in the application.

This is based off of the current code and the documentation found in Documentation/Features.

Last Updated: 29/09/2026

## Tracker

### Primary Table
- Page        - Page name as it appears on the frontend navigation bar
- Tab         - Tab name as it appears on the page
- Feature     - Feature name as found in the code or frontend visual
Implemented - Full, Partial, Placeholder, None
Test        - Test written Y/N
Pass        - Test passed Y/N
QA Sign Off - Date of QA sign off DD/MM/YYYY

Method notes: "Implemented" was verified by tracing each UI action through its hook/service to confirm a real API call vs. a stub/hardcoded value vs. no wiring at all. "Test" reflects whether an assertion in `frontend/tests/**` actually exercises that feature (not just "renders without crashing"). "Pass" and "QA Sign Off" are left blank for manual completion — this pass did not execute the test suite or perform QA.

| Page | Tab | Feature | Implemented | Test | Pass | QA Sign Off |
|------|-----|---------|------------|------|------|-------------|
| Home | (single page) | Logo/branding header | Full (static asset, by design) | N | | |
| Home | (single page) | Features grid (links to pages, filtered by Settings visibility) | Full | N | | |
| Home | (single page) | Footer links (Documentation/Support/Privacy) | Placeholder (dead `#` links) | N | | |
| Monitoring | Dashboard | View consolidated health tiles (8 pillars) | Full | Y | | |
| Monitoring | Dashboard | Loading state while summary fetches | Full | Y | | |
| Monitoring | Dashboard | Error state on summary fetch failure | Full | Y | | |
| Monitoring | RBAC Drift | View open/critical/total findings counts | Full | Y | | |
| Monitoring | RBAC Drift | List drift findings table | Full | Y | | |
| Monitoring | RBAC Drift | Trigger "Run Scan Now" | Full | Y | | |
| Monitoring | RBAC Drift | Remediate an open finding | Full | Y | | |
| Monitoring | RBAC Drift | View manual (out-of-band) GRANT/REVOKE activity feed | Full | N | | |
| Monitoring | RBAC Drift | Periodic review reporting (weekly/monthly access summary) | None (hook/endpoint exist, no UI) | N | | |
| Monitoring | Task Monitoring | List task executions (paginated) | Full | Y | | |
| Monitoring | Task Monitoring | Paginate task results (next/prev) | Full | N | | |
| Monitoring | Task Monitoring | Classify task state into Succeeded/Failed/Running/Other buckets | Full | Y | | |
| Monitoring | Task Monitoring | Resume a suspended task | Full | N | | |
| Monitoring | Task Monitoring | Suspend a task | Full | N | | |
| Monitoring | Task Monitoring | Execute a task on demand | Full | Y | | |
| Monitoring | Task Monitoring | View task DAG (parent/child cascade) | Full | Y | | |
| Monitoring | Task Monitoring | Credit-spike flag indicator on task row | Full | N | | |
| Monitoring | Alert Monitoring | List alert executions (paginated) | Full | Y | | |
| Monitoring | Alert Monitoring | Paginate alert results | Full | N | | |
| Monitoring | Alert Monitoring | Resume a suspended alert | Full | Y | | |
| Monitoring | Alert Monitoring | Suspend an alert | Full | N | | |
| Monitoring | Alert Monitoring | Open "Edit Condition" workbench for an alert | Full | N | | |
| Monitoring | Alert Monitoring | Test alert condition SQL | Full | N | | |
| Monitoring | Alert Monitoring | Save/modify alert condition SQL | Full | N | | |
| Monitoring | Alert Monitoring | Filter alert roster by database | None (doc-specified, not built) | N | | |
| Monitoring | Alert Monitoring | Filter alert roster by action status | None (doc-specified, not built) | N | | |
| Monitoring | Data Ingestion | List Snowpipe status (paginated) | Full | Y | | |
| Monitoring | Data Ingestion | View running/errored pipe counts | Full | N | | |
| Monitoring | Data Ingestion | Refresh a pipe | Full | Y | | |
| Monitoring | Data Ingestion | Pause a pipe | Full | N | | |
| Monitoring | Data Ingestion | Resume a pipe | Full | N | | |
| Monitoring | Data Ingestion | Paginate pipe results | Full | N | | |
| Monitoring | Trust Center | List compliance findings (paginated) | Full | Y | | |
| Monitoring | Trust Center | View aggregate trust/posture score | Full | N | | |
| Monitoring | Trust Center | Remediate a finding directly | Full | Y | | |
| Monitoring | Trust Center | Open "Approve Exception" form | Full | N | | |
| Monitoring | Trust Center | Approve exception with justification + expiry date | Full | N | | |
| Monitoring | Trust Center | Paginate findings | Full | N | | |
| Monitoring | Access History | List column-level access events (paginated) | Full | Y | | |
| Monitoring | Access History | View exfiltration-flag count badge | Full | N | | |
| Monitoring | Access History | Flag/unflag exfiltration indicator per row | Full | Y | | |
| Monitoring | Access History | View query lineage detail (view→table trace) | Full | N | | |
| Monitoring | Access History | Filter access events by column | Partial (service param exists; no UI control) | N | | |
| Monitoring | Access History | Paginate access events | Full | N | | |
| Monitoring | Login History | List login anomalies (paginated) | Full | Y | | |
| Monitoring | Login History | View brute-force flag count badge | Full | Y | | |
| Monitoring | Login History | Block an IP flagged for brute force | Full | N | | |
| Monitoring | Login History | Paginate login anomalies | Full | N | | |
| Monitoring | Login History | Geographic/IP-based access pattern view (per docs) | None (doc-specified, not built) | N | | |
| Monitoring | Notifications | List configured notification channels | Full | Y | | |
| Monitoring | Notifications | Create a new channel (Slack/Teams/Generic Webhook) | Full | Y | | |
| Monitoring | Notifications | Configure min-severity threshold on create | Full | N | | |
| Monitoring | Notifications | Configure subscribed categories on create | Full | N | | |
| Monitoring | Notifications | Send a test notification to a channel | Full | N | | |
| Monitoring | Notifications | View delivery log per channel | Full | N | | |
| Monitoring | Notifications | Email channel type (per docs) | None (UI only offers Slack/Teams/Webhook) | N | | |
| Monitoring | Config & Dashboard | View current monitoring config | Full | Y | | |
| Monitoring | Config & Dashboard | Edit assigned warehouse | Full | Y | | |
| Monitoring | Config & Dashboard | Edit monthly credit cap | Full | N | | |
| Monitoring | Config & Dashboard | Edit log retention days | Full | N | | |
| Monitoring | Config & Dashboard | Edit schedules (raw JSON textarea) | Full | N | | |
| Monitoring | Config & Dashboard | Save configuration | Full | Y | | |
| Monitoring | (cross-tab) | Tab visibility gating via Settings (`7_Monitoring`) | Full | Y | | |
| Monitoring | (cross-tab) | CSV export of monitoring data (per docs) | None (doc-specified, not built) | N | | |
| RBAC | Account Roles | Render role hierarchy DAG | Full | N | | |
| RBAC | Account Roles | Search/highlight role by name | Full | N | | |
| RBAC | Account Roles | Search object access (DB.SCH.TABLE) | Placeholder (input exists, not wired) | N | | |
| RBAC | Account Roles | Search path for user | Placeholder (input exists, not wired) | N | | |
| RBAC | Account Roles | Lineage-only isolation filter | Full | N | | |
| RBAC | Account Roles | Temporary grants overlay | Full | N | | |
| RBAC | Account Roles | Drift findings overlay | Full | N | | |
| RBAC | Account Roles | Large-hierarchy branch collapse / show-all toggle | Full | N | | |
| RBAC | Account Roles | Quick Start Templates panel toggle | Full | N | | |
| RBAC | Account Roles | Select role node → view summary | Full | N | | |
| RBAC | Account Roles | Mutate Grants (modal → Privilege Manager) | Full | N | | |
| RBAC | Account Roles | Assign Users to role (modal → Grant Role form) | Full | N | | |
| RBAC | Account Roles | Add Child role (modal → Create Managed Role) | Full | N | | |
| RBAC | Account Roles | Clone role structure (modal) | Full | N | | |
| RBAC | Account Roles | Navigate to Drift for selected role | Full | N | | |
| RBAC | Account Roles | Inspect Grants (Role Details modal) | Full | N | | |
| RBAC | Account Roles | Archive managed role | Full | N | | |
| RBAC | Account Roles | Activity heatmap overlay (query staleness) | None | N | | |
| RBAC | Database Roles | Role Catalog: create/edit standardized role | Full | N | | |
| RBAC | Database Roles | Role Catalog: toggle role active/inactive | Full | N | | |
| RBAC | Database Roles | Role Catalog: delete standardized role | Full | N | | |
| RBAC | Database Roles | Discovery: onboard unmanaged database | Full | N | | |
| RBAC | Database Roles | Discovery: standardize database roles | Full | N | | |
| RBAC | Database Roles | Discovery: offboard database roles | Full | N | | |
| RBAC | Database Roles | Discovery: deploy roles / view deployment plan | Full | N | | |
| RBAC | Database Roles | Discovery: grant database role to account role | Full | N | | |
| RBAC | Database Roles | Account Role Mapping: create mapping | Full | N | | |
| RBAC | Database Roles | Account Role Mapping: delete mapping | Full | N | | |
| RBAC | Database Roles | Audit Trail: view database governance audit log | Full | N | | |
| RBAC | Database Roles | Periodic/scheduled discovery scan (background) | None | N | | |
| RBAC | Database Roles | Data-share read-only guardrail enforcement | None | N | | |
| RBAC | Role Management | Create Role form (managed role creation) | Full | N | | |
| RBAC | Role Management | Grant Role form (grant role to user/role) | Full | N | | |
| RBAC | Role Management | Manage Privileges (grant/revoke bulk privileges) | Full | N | | |
| RBAC | Role Management | Preview privilege delta before applying | Full | N | | |
| RBAC | Role Management | Pending Approval Queue (view staged mutations) | Full | N | | |
| RBAC | Role Management | Approve/execute staged mutation | None (blocked on OIDC/MFA setup) | N | | |
| RBAC | Reconciliation & Drift | View drift statistics (count, health score) | Full | N | | |
| RBAC | Reconciliation & Drift | View drift findings table | Full | N | | |
| RBAC | Reconciliation & Drift | Focus drift table on a specific role | Full | N | | |
| RBAC | Reconciliation & Drift | Remediate selected drift items | Placeholder (component built but orphaned — never rendered) | N | | |
| RBAC | Reconciliation & Drift | Rogue actor attribution (audit-log parsing) | None | N | | |
| RBAC | Reconciliation & Drift | Scheduled/background drift scanning | None (on-request only) | N | | |
| RBAC | Auto-Revoke & Guardrails | View/edit auto-revoke configuration | Full | N | | |
| RBAC | Auto-Revoke & Guardrails | View/manage guardrail rules | Full | N | | |
| RBAC | Auto-Revoke & Guardrails | View expired grants tab | Full | N | | |
| RBAC | Auto-Revoke & Guardrails | Trigger manual auto-revoke run | Full | N | | |
| RBAC | Auto-Revoke & Guardrails | Scheduled/self-healing daemon (runs every N minutes) | None (manual trigger only) | N | | |
| RBAC | Auto-Revoke & Guardrails | Least-privilege optimizer cards | None | N | | |
| RBAC | Governance Setup | View capability readiness inventory | Full | N | | |
| RBAC | Governance Setup | Expand capability for activation steps | Full | N | | |
| RBAC | Governance Setup | Re-check governance readiness | Full | N | | |
| RBAC | Governance Setup | OIDC/MFA identity configuration flow | None | N | | |
| Users | User Provisioning | Provision new user (identity archetype templates) | Full | N | | |
| Users | User Provisioning | Break-glass admin provisioning path | Full | N | | |
| Users | User Provisioning | View provisioning queue | Full | N | | |
| Users | User Provisioning | View SCIM health status | Full | N | | |
| Users | User Provisioning | View SCIM activity list | Full | N | | |
| Users | User Provisioning | Duplicate username collision 1-click aliasing | None (detection only, no fix action) | N | | |
| Users | User Provisioning | Inbound SCIM ingestion (create/update via webhook) | None | N | | |
| Users | Role & SoD Assignment | Search/select user from identity catalog | Full | N | | |
| Users | Role & SoD Assignment | View user profile & compliance status | Full | N | | |
| Users | Role & SoD Assignment | Role Assignment Workbench (grant/revoke role) | Full | N | | |
| Users | Role & SoD Assignment | Real-time SoD conflict pre-screener | Full | N | | |
| Users | Role & SoD Assignment | SoD Exception Workbench (dual-approval override) | Full | N | | |
| Users | Role & SoD Assignment | JIT elevation modal (request temporary access) | Partial (duration field captured but not sent; role hardcoded) | N | | |
| Users | Role & SoD Assignment | Auto-revoke expired time-bound role grants | Partial (endpoint exists, no scheduler) | N | | |
| Users | User Offboarding | Open offboarding case (scan owned objects) | Full | N | | |
| Users | User Offboarding | Stage 1: disable user / abort sessions | Full | N | | |
| Users | User Offboarding | Stage 2: reassign owned objects / revoke roles & keys | Full | N | | |
| Users | User Offboarding | Stage 3: deferred hard delete after grace period | Full | N | | |
| Users | User Offboarding | Run full remediation pipeline (all steps) | Full | N | | |
| Users | User Offboarding | Export offboarding audit certificate (JSON download) | Full | N | | |
| Users | User Offboarding | SCIM-managed user warning / redirect to IdP portal | Full | N | | |
| Users | User Offboarding | Shared service-account hard-delete guardrail | Full | N | | |
| Users | Credentials & Tokens | View credential health summary metrics | Full | N | | |
| Users | Credentials & Tokens | View credential & token roster | Full | N | | |
| Users | Credentials & Tokens | Enforce key rotation schedule | Full | N | | |
| Users | Credentials & Tokens | Revoke all expired PATs | Full | N | | |
| Users | Credentials & Tokens | Force password change for local-password user | Full | N | | |
| Users | Credentials & Tokens | Dual key-pair rotation workbench | Full | N | | |
| Users | Credentials & Tokens | Password/MFA exposure audit table | Full | N | | |
| Users | Credentials & Tokens | Scheduled Slack/email expiration alerts | None | N | | |
| Users | Partner Access | View partner governance summary metrics | Full | N | | |
| Users | Partner Access | Provision partner account (modal) | Full | N | | |
| Users | Partner Access | Audit partner expirations (auto-teardown) | Full | N | | |
| Users | Partner Access | Partner Governance Workbench (sponsor, network policy, masking) | Full | N | | |
| Users | Partner Access | Sponsor offboarding auto-escalation to manager | None (manual reassignment only) | N | | |
| Users | Service Accounts | View service account inventory & risk | Full | N | | |
| Users | Service Accounts | View compute burn / cost attribution | Full | N | | |
| Users | Service Accounts | Change lookback window (7/30/90 days) | Full | N | | |
| Users | Service Accounts | Service Account Workbench (classify, convert to key-pair, block interactive login) | Full | N | | |
| Users | Service Accounts | Auto-exclude service accounts from SCIM human sync | None (no SCIM sync path exists) | N | | |
| AuthNetwork | Network Explorer | View subnet/CIDR topology table | Full | Y | | |
| AuthNetwork | Network Explorer | Risk score/reason badge per subnet | Full | Y | | |
| AuthNetwork | Network Explorer | Purge stale IP/CIDR | Full | Y | | |
| AuthNetwork | Network Explorer | Interactive topology/routing graph | None | N | | |
| AuthNetwork | Network Explorer | CIDR breadth risk scanner (/16 vs /24 vs /32 tagging) | Partial | N | | |
| AuthNetwork | Authentication | View identity roster (SSO/MFA/Admin/Drift columns) | Full | Y | | |
| AuthNetwork | Authentication | Remediate identity drift | Full | Y | | |
| AuthNetwork | Authentication | SSO adoption rate summary metric | None | N | | |
| AuthNetwork | Authentication | Break-glass admin MFA exemption workflow | None | N | | |
| AuthNetwork | Auth Policies | List auth policies (card grid) | Full | Y | | |
| AuthNetwork | Auth Policies | Create auth policy (MFA/SSO/IP-restricted/enforcement mode) | Full | Y | | |
| AuthNetwork | Auth Policies | Delete auth policy | Full | Y | | |
| AuthNetwork | Auth Policies | Edit/update existing auth policy | None | N | | |
| AuthNetwork | Auth Policies | Phased rollout / grace-period countdown UI | None | N | | |
| AuthNetwork | Network Policies | List network policies (card grid) | Full | Y | | |
| AuthNetwork | Network Policies | Create network policy (scope, IP whitelist) | Full | Y | | |
| AuthNetwork | Network Policies | Delete network policy | Full | Y | | |
| AuthNetwork | Network Policies | Interactive IP sandbox simulator | None | N | | |
| AuthNetwork | Network Policies | VPC rules / blocked IP / bound entities editing | Partial (view only, no add/edit) | N | | |
| AuthNetwork | Service Principal | List service principals w/ rotation status | Full | Y | | |
| AuthNetwork | Service Principal | Register service principal | Full | Y | | |
| AuthNetwork | Service Principal | Rotate key pair (dual-key staging) | Full | Y | | |
| AuthNetwork | Service Principal | Browser-login-on-service-account detector | None | N | | |
| AuthNetwork | Service Principal | Key expiration alert dispatch (Slack/email) | None | N | | |
| AuthNetwork | Sessions | List active sessions w/ anomaly flag | Full | Y | | |
| AuthNetwork | Sessions | Kill session | Full | Y | | |
| AuthNetwork | Sessions | Geographic IP-hopping drill-down detail | Partial | N | | |
| AuthNetwork | Sessions | PAT/OAuth token lifespan ceiling management | None | N | | |
| AuthNetwork | Compliance | View drift events + severity + framework impact | Full | Y | | |
| AuthNetwork | Compliance | Generate evidence pack (framework select) | Partial (logic real, artifact link always null) | Y | | |
| AuthNetwork | Compliance | Validate compliance score (rules engine) | None (backend stub, unused) | N | | |
| AuthNetwork | Compliance | Unified forensic workbench (login+network+query join) | None | N | | |
| AuthNetwork | Audit | View unified audit event stream w/ time window filter | Full | Y | | |
| AuthNetwork | Audit | Export audit events to SIEM (Splunk/Sentinel/Datadog) | Partial (returns count, no delivery pipeline evidence) | Y | | |
| AuthNetwork | Audit | Severity badges on events | Full | Y | | |
| FGAC | Row Access Policies (RLS) | Create RLS policy via condition builder | Full | N | | |
| FGAC | Row Access Policies (RLS) | Advanced SQL mode toggle for expression | Full | N | | |
| FGAC | Row Access Policies (RLS) | Auto-generate policy name/comment | Full | N | | |
| FGAC | Row Access Policies (RLS) | View existing RLS policies | Full | N | | |
| FGAC | Row Access Policies (RLS) | Assign policy entitlement to role | Full | N | | |
| FGAC | Row Access Policies (RLS) | View lookup/entitlement schemas | Full | N | | |
| FGAC | Row Access Policies (RLS) | Dry-run sandbox: preview policy against real data | Full | Y | | |
| FGAC | Row Access Policies (RLS) | Delete/edit RLS policy | None | N | | |
| FGAC | Row Access Policies (RLS) | Performance/query impact analyzer surfaced in UI | None | N | | |
| FGAC | Column-Level Security (CLS) | Create masking (CLS) policy | Full | N | | |
| FGAC | Column-Level Security (CLS) | Classify target column (sensitivity metadata) | Full | N | | |
| FGAC | Column-Level Security (CLS) | Configure masking rule (strategy + RLS/CLS exclusivity guard) | Full | N | | |
| FGAC | Column-Level Security (CLS) | View existing masking policies w/ rules | Full | N | | |
| FGAC | Column-Level Security (CLS) | Delete/edit masking policy or rule | None | N | | |
| FGAC | Column-Level Security (CLS) | Downstream lineage & impact predictor UI | None | N | | |
| FGAC | Column-Level Security (CLS) | Variant/JSON path masking UI | None | N | | |
| FGAC | Tag-Based DDM | Create tag-based rule (scope + tag key/value + policy) | Full | N | | |
| FGAC | Tag-Based DDM | View existing tag bindings | Full | N | | |
| FGAC | Tag-Based DDM | Remove tag binding (double confirmation) | Full | N | | |
| FGAC | Tag-Based DDM | Resolve tag conflict (priority override) | Full | N | | |
| FGAC | Tag-Based DDM | Auto-discovery/regex scanner for untagged PII | None (backend endpoint exists, no UI trigger) | N | | |
| FGAC | Tag-Based DDM | Tag taxonomy management (add/edit keys/values) | None | N | | |
| FGAC | Policy Review | View pending policy reviews | Full | N | | |
| FGAC | Policy Review | Approve/reject review (SoD enforced) | Full | N | | |
| FGAC | Policy Review | Compare SQL (before/after diff) | Full | N | | |
| FGAC | Policy Review | Generate SQL statements button | None (no onClick) | N | | |
| FGAC | Policy Review | Policy-type filter tabs (RLS/Masking/Tag-based) | None (no onClick) | N | | |
| FGAC | Policy Review | SQL preview output panel | None (static placeholder) | N | | |
| FGAC | Policy Review | AST diff inspector / structured diff view | None (plain-text diff only) | N | | |
| FGAC | Policy Review | Break-glass emergency override workbench | None | N | | |
| FGAC | Policy Review | Automated re-attestation scheduler UI | None | N | | |
| FGAC | Coverage Dashboard | Coverage stat tiles (total/protected tables, %, masking count) | Full | N | | |
| FGAC | Coverage Dashboard | Security intelligence overview visualization | None (permanently-animating placeholder) | N | | |
| FGAC | Coverage Dashboard | Unprotected sensitive tables list | Full | N | | |
| FGAC | Coverage Dashboard | RLS effectiveness / CLS granularity progress bars | Placeholder (hardcoded 88%/64%) | N | | |
| FGAC | Coverage Dashboard | One-click auditor compliance pack export | None | N | | |
| DataGovernance | Asset Catalog | Search catalog input | Placeholder (uncontrolled, no filter) | N | | |
| DataGovernance | Asset Catalog | Stat tiles (Databases/Schemas/Tables/Unlabeled) | Placeholder (hardcoded) | N | | |
| DataGovernance | Data Lineage | Lineage search input | Placeholder | N | | |
| DataGovernance | Data Lineage | Source/downstream systems lists | Placeholder (static) | N | | |
| DataGovernance | Data Lineage | Interactive lineage graph | Placeholder (empty-state visual only) | N | | |
| DataGovernance | Quality Metrics | Quality stat tiles | Placeholder (hardcoded) | N | | |
| DataGovernance | Quality Metrics | Recent quality issues table | Placeholder (hardcoded rows) | N | | |
| DataGovernance | Sensitivity Labels | Classification tag list + "Manage" buttons | Placeholder (no onClick) | N | | |
| DataGovernance | Sensitivity Labels | Auto-tagging rule display | Placeholder (static) | N | | |
| DataGovernance | Sensitivity Labels | "Create New Classification Rule" button | Placeholder (no onClick) | N | | |
| SoD | Conflict Matrix | Define role conflict form (name/roleA/roleB/severity) | Full | N | | |
| SoD | Conflict Matrix | Active constraints list + delete | Full | N | | |
| SoD | Conflict Matrix | "Refresh Data" header button | Full | N | | |
| SoD | Violation Scanner | Violation list (unresolved) | Full | N | | |
| SoD | Violation Scanner | Severity filter select | Placeholder (not wired) | N | | |
| SoD | Violation Scanner | "Details" button | Placeholder (no onClick) | N | | |
| SoD | Violation Scanner | "Grant Exception" (resolve violation) | Full | N | | |
| SoD | Exception Audit | Resolved-violations history table | Full | N | | |
| SoD | Break-Glass Exceptions | Active break-glass session display | Placeholder (hardcoded example) | N | | |
| SoD | Break-Glass Exceptions | "Request New Exception" button | Placeholder (no onClick, no service) | N | | |
| SoD | Break-Glass Exceptions | Recent approvals list | Placeholder (hardcoded) | N | | |
| Integrations | Notifications | Channel list (Slack/Email/Teams) | Placeholder (hardcoded; duplicate dead JSX block) | N | | |
| Integrations | Notifications | Alert sensitivity sliders + "Update Preferences" | Placeholder | N | | |
| Integrations | Notifications | Connection params form + "Test Connection"/"Save" | Placeholder (unreachable dead code) | N | | |
| Integrations | Data Tools | Tool selector, auto-create toggle, "Trigger Manual Job Run" | Placeholder | N | | |
| Integrations | Data Tools | Sync stats + "View Sync Logs" | Placeholder (hardcoded) | N | | |
| Integrations | Identity Providers | IdP status cards (Azure/Okta/SCIM) | Placeholder (hardcoded) | N | | |
| Integrations | Identity Providers | Sync settings checkboxes + "Sync Azure Directory" | Placeholder (no onClick) | N | | |
| Integrations | Custom Webhooks | Webhook builder form (name/URL/auth/body) | Placeholder (uncontrolled inputs) | N | | |
| Integrations | Custom Webhooks | "Test Webhook Delivery" / "Save Webhook" | Placeholder (no onClick) | N | | |
| Integrations | Custom Webhooks | Event trigger checkboxes | Placeholder (static) | N | | |
| Integrations | Credentials | Active credentials list | Placeholder (hardcoded) | N | | |
| Integrations | Credentials | Rotation/expiry actions | Placeholder | N | | |
| Integrations | Keys & Certificates | "Generate RSA 2048 Key Pair" | Placeholder (no onClick) | N | | |
| Integrations | Keys & Certificates | Active key pairs list | Placeholder | N | | |
| Integrations | Keys & Certificates | TLS certs + "Auto-Renew Expired Certificates" | Placeholder | N | | |
| Integrations | Network Rules | Egress destinations/ports config | Placeholder | N | | |
| Integrations | Network Rules | "Apply Network Rules" | Placeholder (no onClick) | N | | |
| Integrations | Network Rules | Active rule/rate-limit display | Placeholder | N | | |
| Integrations | Testing | Integration selector + "Run Connectivity Test" | Placeholder | N | | |
| Integrations | Testing | Status/latency tiles + test history | Placeholder | N | | |
| Integrations | Configuration | 5-step config wizard | Placeholder (no persistence) | N | | |
| Integrations | Configuration | Status dashboard + "Edit" links | Placeholder (Edit has no onClick) | N | | |
| Integrations | Audit Log | Event log table + filters | Placeholder (hardcoded) | N | | |
| Integrations | Audit Log | Total events/success rate tiles | Placeholder (hardcoded) | N | | |
| Settings | Navigation Visibility | Page visibility checkbox toggle | Full | N | | |
| Settings | Navigation Visibility | Tab visibility checkbox toggle | Full | N | | |
| Settings | Navigation Visibility | Expand/collapse page row | Full | N | | |
| Settings | Navigation Visibility | "Show All" button | Full | N | | |
| Settings | Navigation Visibility | "Save Changes" button | Full | N | | |
| Settings | Environment Simulation | SCIM simulation toggle | Partial (local state, persists only on next Save) | N | | |
| Settings | Engine Connections (per docs) | Engine connection management | None (no tab/code exists) | N | | |
| Settings | Platform Governance Defaults (per docs) | Compliance default settings | None (no tab/code exists) | N | | |
| Settings | Platform RBAC/Delegation (per docs) | Delegated administration | None (no tab/code exists) | N | | |
| Templates | Template Library | Template cards + "Apply Template" | Placeholder (no onClick) | N | | |
| Templates | Sector Guidance | Industry selector + health-check focus list | Placeholder (no onClick) | N | | |
| Templates | Role Register | Role table + search filter | Placeholder (static, unwired search) | N | | |
| Templates | Change Requests | Request form (type/priority/justification) + submit | Placeholder (unbound, no onClick) | N | | |
| Templates | Change Requests | Active requests list | Placeholder (static) | N | | |
| Templates | Compliance Docs | Document cards + "Download PDF" | Placeholder (no href/onClick) | N | | |
| Templates | Access Review | Quarter select, "Generate Checklist", stat tiles, review table | Placeholder (all static/unbound) | N | | |
| Templates | Bespoke Approvals | Approval form (user/duration/privilege/justification) + submit | Placeholder (unbound, no onClick) | N | | |
| Templates | Best Practices | Article/guide cards | Placeholder (non-clickable) | N | | |
| Templates | Training | Onboarding checklist, session cards, "Start Exam" | Placeholder (static, no onClick) | N | | |
| Templates | Audit Trail | Stat tiles, event list, export/date-range controls | Placeholder (all static/unwired) | N | | |
| KnowledgeBase | Browse Documentation | Document grid (6 cards) + preview panel | Placeholder (static; preview doesn't react) | N | | |
| KnowledgeBase | Browse Documentation | "Download PDF" | Placeholder (no onClick) | N | | |
| KnowledgeBase | Search | Search input + frequent tags | Placeholder (uncontrolled, no logic) | N | | |
| KnowledgeBase | Information | Stat tiles, coverage bars | Placeholder (hardcoded) | N | | |
| KnowledgeBase | Information | "Export Index" / "Submit Feedback" | Placeholder (no onClick) | N | | |
| Migration | Assessment | Stat cards + findings list | Placeholder (hardcoded, no real scan) | N | | |
| Migration | Import & Normalize | Role mapping display, target hierarchy select, "Map Role" | Placeholder (unbound/no onClick) | N | | |
| Migration | Plan & Dry Run | Generated SQL preview, conflicts list, "Commit Plan" | Placeholder (static, no onClick) | N | | |
| Migration | Staged Execution | Phase progress bars (3 phases) | Placeholder (hardcoded, no polling) | N | | |
| Migration | Cleanup | Legacy artifact list, "Execute Cleanup", rollback note | Placeholder (no onClick) | N | | |
| Migration | Sector-Specific | Sector select, blueprint text, guardrails, "Apply Sector Standards" | Placeholder (select doesn't drive content) | N | | |
| Migration | Post-Migration | Validation stat cards, health checklist, adoption chart | Placeholder (hardcoded, all "passed") | N | | |
| HealthChecks | Dormancy Sweeper | Threshold input + "Scan Inactive Identities" | Placeholder (no onClick) | N | | |
| HealthChecks | Privilege Footprint | Stat cards + "Scan Privilege Distribution" | Placeholder | N | | |
| HealthChecks | Future Grants | Coverage bars + "Audit Grant Alignment" | Placeholder | N | | |
| HealthChecks | Network Perimeter | Policy stats, blocked-access list, "Run External Exposure Scan" | Placeholder | N | | |
| HealthChecks | Resource Auditor | Efficiency score + actions-required list | Placeholder | N | | |
| HealthChecks | Health Dashboard | Metric tiles + posture timeline chart | Placeholder | N | | |
| AI (per docs; not built) | Agent Scope / Model Egress / Index Security / RAG Audit | Entire page | None — no page, route, or component exists | N | | |

## Secondary Feature Lookup Table
Feature - Feature name
Detail  - Detailed description of the feature

| Feature | Detail |
|---------|--------|
| Features grid | Home-page card grid linking to each governance page, filtered by Settings-driven page visibility. |
| Footer links | Static footer links to Documentation/Support/Privacy that currently go nowhere (`href="#"`). |
| View consolidated health tiles | 8-pillar KPI grid (health %, drift, tasks, ingestion, login rate, trust score, channels, credit usage). |
| Drift findings table | Table of RBAC drift findings with entity, type, grant, severity, status columns. |
| Run Scan Now | Triggers an on-demand RBAC drift scan. |
| Remediate a drift/compliance finding | One-click action to fix a specific flagged finding via its remediation endpoint. |
| Manual (out-of-band) activity feed | Raw feed of GRANT/REVOKE actions made outside the normal sync process. |
| Periodic review reporting | Documented weekly/monthly RBAC access summary; hook/endpoint exist but nothing renders them. |
| Task execution list | Table of Snowflake task runs with state, duration, and error detail. |
| Task state classification | Local logic mapping raw Snowflake states into Succeeded/Failed/Running/Other buckets for display. |
| Resume/Suspend/Execute task or alert | Per-row lifecycle control buttons calling the relevant control endpoint. |
| Task DAG view | Shows parent/child task cascade for a selected task. |
| Credit-spike flag | Badge shown on a task row when abnormal credit consumption is detected. |
| Alert condition workbench | Inline panel to view, test, and save the SQL condition behind an alert. |
| Alert roster filters (database/status) | Documented dropdown filters shown in the tab's own spec mockup but never built. |
| Snowpipe status list | Table of pipe status with pause/resume/refresh controls. |
| Trust Center findings | Compliance/security posture findings table with severity and status. |
| Approve Exception | Form to grant a time-bound exception to a finding with justification and expiry date. |
| Access history list | Column-level access event log (user, role, view, base table, rows, exfiltration flag). |
| Exfiltration flag | Per-row and aggregate indicator of suspicious bulk data access. |
| Query lineage detail | Shows source→table trace for a selected access event. |
| Login anomalies list | Failed/anomalous login table with a brute-force flag badge. |
| Block an IP | Per-row action to block an IP flagged for brute-force login attempts. |
| Geographic/IP-based access patterns | Documented map/geo visualization of login origin; not built anywhere. |
| Notification channels | Configured Slack/Teams/Webhook destinations for monitoring alerts, with create/test/delivery-log actions. |
| Email channel type | Documented as a supported notification channel; the create form only offers Slack/Teams/Webhook. |
| Monitoring configuration | Warehouse, credit cap, retention days, and schedules for the monitoring subsystem, edited via a config form. |
| Tab visibility gating | Filters which Monitoring tabs render based on the Settings page's per-tab visibility flags. |
| CSV export (Monitoring) | Documented report format; no export control exists in any monitoring panel. |
| Role hierarchy DAG | Interactive graph of the account role tree, built with React Flow. |
| Search object access / search path for user | Two search inputs on the Account Roles graph whose values are captured but never used to filter or highlight. |
| Lineage-only isolation filter | Restricts the visible role tree to ancestors/descendants of the selected role. |
| Temporary grants / drift findings overlay | Colors graph nodes holding expiring grants or flagged drift. |
| Large-hierarchy collapse | Auto-collapses deep branches above 500 roles, with manual show-all override. |
| Role node action modals | Mutate Grants, Assign Users, Add Child, Clone, Inspect Grants, and Archive actions available from a selected role node. |
| Activity heatmap overlay | Documented feature to shade nodes by query staleness; not present in the shipped graph component. |
| Role Catalog CRUD | Create, edit, toggle, and delete entries in the standardized database-role catalog. |
| Database role discovery | Onboard/standardize/offboard/deploy actions that bring an unmanaged database's roles under governance. |
| Account Role Mapping | Maps a standardized database-role level to an account role used on every deploy. |
| Periodic/scheduled discovery scan | Documented background auto-detection of new databases/schemas; only on-demand discovery exists. |
| Data-share read-only guardrail | Documented control to force read-only grants on imported shares; not implemented. |
| Create/Grant Role forms | Forms to create a new managed role or grant an existing role to a user/role. |
| Manage Privileges | Grants/revokes object-level privileges on a role via a matrix UI, with a preview-before-apply diff. |
| Pending Approval Queue | Lists mutations staged for four-eyes approval. |
| Approve/execute staged mutation | Documented approval-execution action; blocked pending OIDC/MFA setup. |
| Remediate selected drift items (RBAC) | A fully-wired remediation component exists but is orphaned — never imported by any page. |
| Rogue actor attribution | Documented feature to attribute out-of-band changes to specific users via audit logs; not implemented. |
| Auto-revoke configuration & guardrail rules | Settings and policy rules controlling the auto-revoke/self-healing subsystem. |
| Scheduled self-healing daemon | Documented periodic auto-revoke worker; only a manual trigger exists today. |
| Least-privilege optimizer cards | Documented feature to surface unused-grant dismissal suggestions; not implemented. |
| Governance capability readiness inventory | Lists backend integration prerequisites (OIDC, MFA, provider adapters) and their ready/not-ready status. |
| OIDC/MFA identity configuration flow | Documented Phase 4 identity/MFA setup; no UI or backend exists yet. |
| Provision new user | Creates a user via an identity-archetype template (Human SSO, Service Principal, Break-Glass). |
| Provisioning queue / SCIM health | Read-only views of pending provisioning requests and SCIM sync health/activity. |
| Duplicate username collision aliasing | Documented one-click fix for username collisions; detection exists, the fix action does not. |
| Inbound SCIM ingestion | Documented SCIM 2.0 webhook endpoints for user CRUD from an IdP; none exist. |
| Role Assignment Workbench | Grants or revokes roles for a selected user. |
| Real-time SoD conflict pre-screener | Flags separation-of-duties conflicts as roles are selected, before granting. |
| SoD Exception Workbench | Dual-approval override flow for granting a conflicting role with justification. |
| JIT elevation modal | Requests time-bound elevated access; duration field is captured but not sent, granted role is hardcoded. |
| Auto-revoke expired time-bound grants | Endpoint exists to revoke expired grants but must be triggered manually. |
| Offboarding case & staged remediation | Scans a user's owned objects then runs disable → reassign/revoke → deferred hard-delete stages. |
| Offboarding audit certificate | Downloadable JSON record of an offboarding case's full timeline. |
| SCIM-managed user warning | Warns when a user is IdP-managed and links to the external portal instead of allowing direct edits. |
| Shared service-account hard-delete guardrail | Blocks permanent deletion of accounts flagged as shared/service accounts. |
| Credential health summary & roster | Aggregate stats and per-identity table of credential/key/PAT/password age and rotation status. |
| Dual key-pair rotation workbench | Zero-downtime staged rotation using a secondary RSA key before promoting it. |
| Password/MFA exposure audit | Lists local-password accounts and flags those missing MFA. |
| Scheduled credential expiration alerts | Documented Slack/email delivery for upcoming credential expiry; computation exists, no delivery. |
| Partner governance summary & workbench | Aggregate stats plus per-partner management of sponsor, network policy, and masking verification. |
| Sponsor offboarding auto-escalation | Documented automatic reassignment of orphaned partner sponsorships; only manual reassignment exists. |
| Service account inventory & risk | Lists non-human identities with auth mode, owner, and risk classification. |
| Service Account Workbench | Manages a selected account's classification, auth-mode conversion, and login-guard policy. |
| Auto-exclude service accounts from SCIM sync | Documented exclusion rule; no SCIM sync path exists at all for it to exclude from. |
| Network topology table | Table of observed subnets with policy associations, connection counts, and last-active time. |
| Subnet risk score/reason badge | Colour-coded LOW/MEDIUM/HIGH/CRITICAL badge with tooltip explanation. |
| Purge stale IP/CIDR | Removes a subnet with no recent traffic from tracked policies. |
| Interactive topology/routing graph | Documented visual node-link diagram of client-to-database connections; only a table exists. |
| CIDR breadth risk scanner | Explicit /32 vs /24 vs /16 subnet-size risk classification beyond the generic score. |
| Identity roster (auth) | Table of users/service accounts with auth method, SSO, MFA, admin flag, and drift status. |
| SSO adoption rate metric | Documented aggregate percentage-of-users-on-SSO stat; not built. |
| Break-glass MFA exemption | Documented emergency MFA exemption workflow for designated admin accounts; not built. |
| Auth/Network Policy CRUD | Card-based create/list/delete for authentication and network policies. |
| Auth policy edit | Documented ability to modify an existing auth policy in place; only create/delete exist. |
| Phased rollout / grace-period UI | Documented visual indicator of audit-only vs grace-period vs strict enforcement timelines; not built. |
| Interactive IP sandbox simulator | Documented tool to test whether an IP would be allowed/blocked before applying a policy; not built. |
| Service principal registry & rotation | Registry of non-human accounts with owner, auth type, key age, and dual-key rotation. |
| Browser-login-on-service-account detector | Documented flag for service accounts logging in via Snowsight instead of API/driver; not built. |
| Session inventory & kill | Live session table with anomaly flag and one-click termination. |
| Geographic IP-hopping drill-down | Documented detailed view of a session's IP change history; only a generic anomaly flag exists. |
| Drift events & evidence pack | Compliance drift list plus a named auditor evidence-pack generator (currently always returns a null artifact link). |
| Validate compliance score | Documented rules-engine compliance check; exists as an explicit backend stub, unused by any endpoint. |
| Unified forensic workbench | Documented single timeline joining login history, network blocks, and query history; not built. |
| Unified audit event stream | Filterable (1h/24h/7d) table of audit events with severity badges. |
| Export audit events to SIEM | Sends events to Splunk/Sentinel/Datadog; returns a count but no confirmed outbound delivery pipeline. |
| RLS condition builder | Visual AND/OR condition rows compiled into a SQL row-access policy expression, with an advanced raw-SQL mode. |
| RLS dry-run sandbox | Samples real table rows and shows before/after visibility under a chosen policy. |
| RLS/CLS policy edit or delete | Documented ability to modify or remove an existing policy; not available for either RLS or CLS once created. |
| Performance/query impact analyzer (RLS) | Documented latency/credit estimation for a policy surfaced in the UI; backend exists, no UI hookup found. |
| CLS masking policy flow | Create policy → classify column sensitivity → configure masking rule/strategy → view existing rules. |
| Downstream lineage & impact predictor (CLS) | Documented warning for masking changes that would break joins/group-bys; no frontend surface found. |
| Variant/JSON path masking UI | Documented masking of nested JSON/VARIANT fields; backend endpoint exists, not exposed in the form. |
| Tag-Based DDM rule management | Create/view/remove tag-key-to-policy bindings, with priority-based conflict resolution. |
| Auto-discovery/regex PII scanner | Documented scanner suggesting tags for likely-PII columns; backend endpoint exists, no UI trigger. |
| Tag taxonomy management | Documented ability to add/edit the allowed tag keys/values catalog; currently read-only. |
| Policy Review queue | Pending-review list with SoD-enforced approve/reject and a before/after SQL text diff. |
| Generate SQL statements / filter tabs (Policy Review) | UI controls present but non-functional (no onClick handlers). |
| AST diff inspector | Documented structured, syntax-aware SQL diff; only a plain-text diff exists. |
| Break-glass override workbench (FGAC) | Documented temporary policy bypass tracking UI; backend endpoint exists, no UI. |
| Automated re-attestation scheduler | Documented surfacing of 90-day recertification due dates; backend endpoint exists, no UI. |
| Coverage Dashboard stat tiles | Total/protected table counts, coverage %, and masking rule count. |
| Security intelligence visualization | Documented chart of policy overlap/coverage; currently a permanently-animating placeholder. |
| RLS effectiveness / CLS granularity bars | Progress bars hardcoded to fixed percentages, not sourced from any API field. |
| Auditor compliance pack export (FGAC) | Documented one-click export from the Coverage Dashboard; the only working evidence-pack generator lives on the Auth & Network Compliance tab instead. |
| Asset Catalog / Data Lineage / Quality Metrics / Sensitivity Labels | Four Data Governance tab mockups — search, stats, graphs, and classification management, all static/hardcoded with no backend wiring. |
| SoD Conflict Matrix | Define, list, and delete role-pair conflict constraints — genuinely wired to a real API. |
| SoD Violation Scanner | Lists unresolved SoD violations and resolves them via a "Grant Exception" action — wired; severity filter and Details button are not. |
| SoD Exception Audit | Historical table of resolved SoD violations, derived from the same live violations data. |
| SoD Break-Glass Exceptions | Emergency elevated-access session UI; entirely hardcoded with no backing service. |
| Integrations page (all tabs) | Notifications, Data Tools, Identity Providers, Webhooks, Credentials, Keys & Certificates, Network Rules, Testing, Configuration, Audit Log — a fully-built UI shell with no backend wiring anywhere; every action is a static mockup. |
| Settings: Navigation Visibility | Toggle which pages/tabs appear in the app nav, with batch save and "Show All" — genuinely wired. |
| Settings: Environment (SCIM) Simulation | Mocks an active SCIM identity-sync for testing UI banners/lockouts; persists only via the shared batch-save call. |
| Settings: Engine Connections / Governance Defaults / Delegated Admin | Three tabs described in the Settings docs with no corresponding tab or code in the app at all. |
| Templates page (all tabs) | Template Library, Sector Guidance, Role Register, Change Requests, Compliance Docs, Access Review, Bespoke Approvals, Best Practices, Training, Audit Trail — ten static mockup sections for a not-yet-built governance-templates workflow engine. |
| Knowledge Base page (all tabs) | Browse Documentation, Search, Information — a static documentation browsing shell with no real content index or search. |
| Migration Studio page (all tabs) | Assessment, Import & Normalize, Plan & Dry Run, Staged Execution, Cleanup, Sector-Specific, Post-Migration — a full 7-stage migration wizard UI with no backend plan/state machine behind it. |
| Health Checks page (all tabs) | Dormancy Sweeper, Privilege Footprint, Future Grants, Network Perimeter, Resource Auditor, Health Dashboard — static security-posture scan mockups with no real scanning logic. |
| AI page | Documented page (Agent Scope, Model Egress, Index Security, RAG Audit tabs) with zero corresponding frontend code — no route, page, or component exists. |

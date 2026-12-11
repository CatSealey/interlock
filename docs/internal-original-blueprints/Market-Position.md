# Market Position Insight

Pitching an application like **InterLock**—which bridges operational database security, access orchestration (RBAC/RLS), and risk modeling (SoD)—puts you at the intersection of three major software categories.

Because InterLock is a cross-platform, enterprise-grade product (Snowflake first, with Databricks and other platforms to follow), you will be competing against established giants and specialized security players.

Your competition can be mapped across four distinct pillars:

---

## 1. The Native Platform Capabilities (The Baseline Threat)

Before a company buys a third-party tool, they will look at what their existing database already does.

* **Snowflake Horizon & Databricks Unity Catalog:** Both platforms have heavily invested in native data governance. They provide native **RBAC**, Row-Level Security (**RLS**), Column-Level Masking, and basic object auditing out of the box.
* **The Gap You Fill:** These native tools are *platform-specific silos*. A company running a multi-platform environment (e.g., Databricks for AI/ML pipelines and Snowflake for BI) cannot easily manage cross-platform policies from a single pane of glass. Furthermore, native tools usually lack advanced Segregation of Duties (SoD) risk modeling and automated exception workflows.

## 2. Advanced Data Security Platforms (The Direct Competition)

These companies do exactly what you are aiming for: they abstract access rules away from the database engine so security policies can be written once and deployed everywhere.

* **Immuta:** One of your closest competitors. Immuta specializes in fine-grained access control, automated RLS, and data masking across Snowflake, Databricks, Starburst, and cloud data lakes. It features strong data discovery and privacy compliance controls.
* **Satori:** Satori operates as a "data access controller" (a proxy layer) that sits between the user and the database. It provides real-time monitoring, RBAC/ABAC orchestration, automatic PII discovery, and "just-in-time" data access request workflows.
* **Privacera:** Built on Apache Ranger, Privacera focuses on multi-platform data access governance, specifically targeting hybrid cloud environments, Databricks, and traditional data warehouses.

## 3. Data Governance & Catalog Platforms (The Broad Competitors)

These platforms are typically bought by Data Stewards and Chief Data Officers for data visibility, but they have been aggressively buying or building access-control features.

* **Alation & Atlan:** Excellent at the "Data Governance and Best Practice guides" part of your pitch. They excel at data catalogs, lineage, and business glossaries.
* **Collibra:** The enterprise heavyweight in data governance. It handles data quality, lineage, and privacy workflows.
* **The Gap You Fill:** While these tools are great for metadata and cataloging, they usually rely on integrations to *enforce* security. InterLock is more "action-oriented" (e.g., running violation scans, auto-revoking privileges, triggering health checks).

## 4. Identity Governance & GRC Platforms (The Compliance Competitors)

When an enterprise enterprise looks at "User Management," "Authentication Network Security," and "Segregation of Duties (SoD)," they often look toward Identity and Access Management (IAM) tools.

* **SailPoint / Saviynt:** These are Identity Governance and Administration (IGA) platforms. They handle enterprise-wide user provisioning, role lifecycles, and SoD auditing.
* **Pathlock:** A specialist in Access GRC and SoD compliance tracking across ERPs and databases.
* **The Gap You Fill:** These IT-centric tools are often "data-blind." They know *who* has a database role, but they don't understand data-specific concepts like a Snowflake `FUTURE GRANT` error or schema-level drift.

---

## 💡 How to Position InterLock to Win

To stand out against this heavy competition, your pitch should focus on your unique combination of features. Most tools do *one* thing well; InterLock's advantage is the intersection:

| Competitor Category | What They Do Well | Where InterLock Wins (Your Moat) |
| --- | --- | --- |
| **Data Security (Immuta/Satori)** | Dynamic RLS and data masking. | You offer **SoD conflict modeling**, **Health Checks** (like tracking warehouse efficiency/dormancy), and **Migration Studio** features. |
| **Data Catalogs (Atlan/Alation)** | Lineage, metadata, and data documentation. | You are a **Security & Access Enforcement engine**, not just a passive catalog. You write back to the DB to remediate drift. |
| **Identity GRC (SailPoint/Pathlock)** | Rigorous SoD and user lifecycles. | You possess **deep data-tier intelligence** (e.g., parsing network perimeter rules, task failures, and indirect inheritance specific to data platforms). |

### Your Winning Narrative:

> *"Existing tools either manage identity (SailPoint), list metadata (Atlan), or protect queries (Immuta). **InterLock is a Data-Tier GRC and Operational Security platform.** We don't just secure the data; we secure the infrastructure running it by actively monitoring task failures, tracking network perimeter drift, enforcing dual-signer break-glass exceptions, and auditing platform health across both Snowflake and Databricks from a unified dashboard."*
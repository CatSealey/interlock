# Best Practices & Guardrails Tab

## 1. Overview & Business Value
The **Best Practices** tab acts as an automated architecture reviewer and operational guardrail advisor. It continuously scans data platform configurations against industry standards (Snowflake Architectural Framework, CIS Benchmarks, Cloud Data Management Capabilities) to identify anti-patterns, security gaps, and performance inefficiencies.

---

## 2. Management Difficulties Addressed
* **Anti-Pattern Proliferation:** Direct object grants to user accounts, excessive use of higher-level administrative roles (`ACCOUNTADMIN`), and shared personal service accounts.
* **Performance Degradation:** Overly complex role inheritance chains slowing down query compilation and role activation times.
* **Cost Inefficiencies:** Idle warehouses attached to over-privileged roles running unmonitored queries.
* **Knowledge Gaps:** Database administrators lacking clarity on engine-specific security best practices.

---

## 3. Core Governance Features & Controls

### 3.1. Automated Guardrail & Anti-Pattern Scanner
Scans database platform configuration in real time to catch anti-patterns:
* 🚨 **Direct User Grants:** Flags any direct `GRANT SELECT/USAGE` to individual users instead of roles.
* 🚨 **Over-Privileged Service Accounts:** Detects service accounts holding administrative or broad write access.
* 🚨 **Dormant High-Privilege Roles:** Identifies powerful roles unassigned or unused for $>60$ days.
* 🚨 **Missing Default Roles:** Flags users operating without configured default roles or default warehouses.

### 3.2. Architecture Health & Risk Scoring Index
* Calculates a holistic **Platform Health Score (0–100%)** based on:
  * Security Posture (40%)
  * Privilege Minimalisation (30%)
  * Naming Standardization (15%)
  * Performance & Cleanliness (15%)

### 3.3. Interactive Remediation Playbooks
* Provides single-click actionable remediation cards:
  * *Example Card:* "Convert 14 Direct User Grants on `PROD_DB` to Schema Role `SC_PROD_READ`."
  * *Action Button:* [Generate & Preview Migration DDL]

### 3.4. Cross-Database Governance Guardrails
* Standardized guidance engine covering engine-specific best practices:
  * **Snowflake:** Secondary roles usage guidelines, network policy attachment rules, query tag enforcement.
  * **Databricks:** Unity Catalog metastore isolation, service principal token management.
  * **BigQuery:** Dataset-level vs. project-level access controls, service account key rotation.

---

## 4. Platform Anti-Pattern Remediation Summary

| Anti-Pattern Detected | Operational Risk | Automated Remediation Action |
| :--- | :--- | :--- |
| Direct Object Grant to User | Bypasses RBAC hierarchy; untracked access | Encapsulate grant into Schema Role; assign role to user |
| User with `ACCOUNTADMIN` Default | Accidental execution of administrative actions | Reset default role to operational role (`ANALYST`) |
| Shared Service Account | Loss of non-repudiation in audit trails | Enforce individual Key-Pair authenticated service principals |
| Unrestricted Network Access | Vulnerable to IP spoofing & unauthorized network calls | Attach Network Policy restricting access to CIDR ranges |

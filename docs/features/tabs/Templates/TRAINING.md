# Training & Enablement Tab

## 1. Overview & Business Value
The **Training** tab provides interactive learning modules, governance guidelines, and role-based onboarding paths for platform users, data engineers, and security administrators. It ensures that organizational data governance policies are understood, adopted, and correctly executed across teams.

---

## 2. Management Difficulties Addressed
* **User Friction & Resistance:** Employees bypassing governance processes because they find access request tools confusing.
* **Accidental Data Mishandling:** Analysts misconfiguring public shares or queries due to lack of understanding of data sensitivity levels.
* **Onboarding Lag:** New hires waiting weeks to understand how to request the correct database access for their roles.

---

## 3. Core Governance Features & Controls

### 3.1. Role-Based Learning Tracks
Customized training curriculum based on user persona:
* **Business Analyst Track:** Requesting access, understanding masked data, compliance basics.
* **Data Engineer Track:** Building RBAC-compliant schemas, applying data tags, authoring safe DDLs.
* **Security Admin Track:** Campaign orchestration, drift remediation, emergency break-glass procedures.

### 3.2. Simulated Access Request Sandbox
* Interactive sandbox environment allowing new users to practice submitting access requests, reviewing blast radius previews, and understanding approval workflows without impacting production systems.

### 3.3. Automated Knowledge Checks & Recertification
* Short, periodic micro-quizzes verifying user understanding of data handling guidelines (e.g., PHI handling, password security).
* Completion status linked to identity provider profiles; mandatory for retaining elevated database privileges.

### 3.4. Contextual In-App Guidance & Tooltips
* Embedded micro-learning tooltips throughout the platform (e.g., explaining why a specific role cannot be assigned directly or how dynamic masking alters query output).

---

## 4. Enablement Matrix by Persona

| Persona | Primary Learning Objective | Core Modules Covered | Certification Frequency |
| :--- | :--- | :--- | :--- |
| **Data Consumer / Analyst** | Compliant access requests & data usage | Governance Basics, Data Classifications | Annual |
| **Data Engineer** | Building compliant data structures | Standard Blueprint Authoring, DDM & RLS | Bi-Annual |
| **Database Administrator** | Platform security & drift control | Cycle Prevention, Drift Remediation | Annual |
| **Compliance Auditor** | Evidence extraction & verification | Audit Trail Inspection, Assurance Export | On-Demand |

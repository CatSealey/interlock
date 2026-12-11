# Specification: Partner & Third-Party Access Tab (User Management)

## 1. Executive Overview & Management Pain Points

Granting third-party vendors, external contractors, and consulting partners access to data platforms creates severe security risks:

* **Permanent Access Exposure:** Partner access granted for temporary projects lingering indefinitely after contracts end.
* **Network Boundary Violations:** External contractors logging in from unauthorized networks or home Wi-Fi instead of partner-owned corporate networks.
* **PII / Data Exfiltration Risk:** Partners given broad role access exposing confidential customer PII or raw financial tables.
* **Lack of Sponsor Accountability:** Third-party accounts created without registering an internal employee business sponsor responsible for access reviews.

This specification details the **Partner Access Tab**, offering mandatory internal sponsor assignment, time-bound auto-teardown schedules, network isolation enforcement, and partner-specific data masking rules.

---

## 2. Tab Architecture & UI Layout

The Partner Access Tab consists of 4 primary operational zones:

1. **Partner Account Roster & Expiration Tracker**: Active third-party users, assigned vendor organizations, and contract end dates.
2. **Internal Sponsor & Accountability Inspector**: Mapping external users to internal business sponsors.
3. **Partner Network Policy & IP Configurator**: Restricting connection origin to partner CIDR blocks.
4. **Data Isolation & Masking Verification Panel**: Ensuring partner roles are bound to masked views or row-access policies.

```text
+---------------------------------------------------------------------------------------------------+
| [User Provisioning] [Role & SoD Assignment] [User Offboarding] [Credentials & Tokens] [Partner Access] |
+---------------------------------------------------------------------------------------------------+
| PARTNER & THIRD-PARTY ACCESS GOVERNANCE                                                           |
| Active Partner Users: 14   Expiring Access (<14d): 3 ⚠   Unassigned Sponsor: 0                   |
| [ + PROVISION PARTNER ACCOUNT ] [ AUDIT PARTNER EXPIRATIONS ]                                     |
+---------------------------------------------------------------------------------------------------+
| PARTNER USER ROSTER                                                                               |
| Partner User     | Vendor Firm      | Internal Sponsor   | Expiration Date | IP Policy Status | Risk |
| -----------------+------------------+--------------------+-----------------+------------------+------|
| ALEX_VENDOR      | Acme Consulting  | `mgr@company.com`  | 2026-08-15 (11d)| PARTNER_ACME_IP  | MEDIUM|
| SARAH_AUDITOR    | Big4 Audit Firm  | `ciso@company.com` | 2026-08-08 (4d) | AUDITOR_STRICT   | HIGH ⚠|
+---------------------------------------------------------------------------------------------------+
| PARTNER GOVERNANCE WORKBENCH (Selected: ALEX_VENDOR)                                              |
| Vendor Details: Acme Consulting (Contract Ref: #CNT-9920)                                         |
| Assigned Role  : `ROLE_PARTNER_ANALYST` (Bound to Masked Views)                                 |
| Allowed IP CIDR: `184.22.10.0/24` (Acme Corporate VPN Only)                                     |
| Expiration Date: 2026-08-15 (Auto-teardown scheduled)                                            |
|                                                                                                   |
| [ EXTEND ACCESS (+30 DAYS) ] [ IMMEDIATELY REVOKE PARTNER ] [ RE-SEND SPONSOR ATTESTATION ]       |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Mandatory Internal Sponsor Assignment

* Every partner account must be assigned an active internal employee **Business Sponsor**.
* Requires monthly sponsor attestation to confirm the third-party contractor still requires database access.

### 3.2 Automated Time-Bound Teardown & SCIM Sync

* Enforces strict contract end dates on partner accounts.
* Automatically soft-locks the user and revokes roles when the contract expiration date is reached.
* Sends a SCIM status update (`"active": false`) back to the IdP to inform administrators that the vendor's database access contract has expired.

### 3.3 Partner Network Perimeter Isolation

* Binds partner users to custom **Partner Network Policies** restricting access strictly to vendor corporate IP ranges.
* Blocks partner logins from corporate VPNs or public home IP addresses.

### 3.4 Data Masking & RLS Guardrails

* Verifies that partner roles are restricted to masked views or protected by Row-Level Security (RLS) policies to prevent PII exposure.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Partner Isolation** | User-level `NETWORK_POLICY` | IP Access Lists per Principal | Host `pg_hba.conf` Rules |
| **Time-Bound Expiration** | Scheduled Task / InterLock Engine | Account API Expiration Schedule | Account Expiry (`VALID UNTIL`) |
| **Data Protection** | Masking Policy & RLS | Unity Catalog Dynamic Masking | Postgres Row Security Policies |

---

## 5. REST API & Data Schema

```json
{
  "partner_username": "ALEX_VENDOR",
  "vendor_organization": "Acme Consulting",
  "internal_sponsor_email": "mgr@company.com",
  "contract_expiration_date": "2026-08-15T00:00:00Z",
  "allowed_cidr_blocks": ["184.22.10.0/24"],
  "assigned_role": "ROLE_PARTNER_ANALYST",
  "data_masking_enforced": true
}

```

---

## 6. Edge Cases & Exception Handling

* **Sponsor Offboarding Escalation:** If an internal business sponsor is offboarded from the company, InterLock flags all sponsored partner accounts and reassigns them to the sponsor's manager for immediate re-attestation.

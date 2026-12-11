# Specification: Network Policies Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Network policies enforce perimeter controls by restricting access to specific IP addresses, CIDR blocks, or cloud private link endpoints. Governance challenges include:

* **Scope Overrides & Conflicts:** Account-level allowlists being unexpectedly bypassed or overridden by user-level policies.
* **Public Internet Exposure:** High-privilege admin logins executed from uncontrolled home networks or public Wi-Fi.
* **Vendor & Partner Access Controls:** Difficulty isolating partner accounts to partner-owned networks with automated expiration dates.
* **Policy Syntax Differences:** Managing IP allowlists across different cloud data warehouses with different network DDL syntaxes.

This specification details the **Network Policies Tab**, managing multi-scope policy bindings, contractor expiration schedules, and interactive IP testing.

---

## 2. Tab Architecture & UI Layout

The Network Policies Tab consists of 4 primary operational zones:

1. **Network Policy Roster & Scope Matrix**: Active policies and their attachments (Account vs User vs Role).
2. **Policy Rule Editor & CIDR Configurator**: Defining allowed and blocked IP ranges.
3. **Interactive IP Simulator / Tester**: Sandbox tool testing whether a specific IP address will be allowed or blocked.
4. **Temporary Access & Expiration Scheduler**: Auto-teardown engine for partner IP rules.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Service Principals] |
+---------------------------------------------------------------------------------------------------+
| NETWORK POLICY & PERIMETER GOVERNANCE                                                             |
| Active Network Policies: 6   Account Default Policy: [ CORP_GLOBAL_PERIMETER ]                   |
| Unprotected Admin Users: 0   Total Allowed CIDRs: 24   Total Blocked CIDRs: 12                  |
| [ + CREATE NETWORK POLICY ] [ TEST IP AGAINST POLICIES ]                                          |
+---------------------------------------------------------------------------------------------------+
| NETWORK POLICY ROSTER                                                                             |
| Policy Name            | Scope Attachment   | Allowed IP / CIDRs         | Blocked IP / CIDRs | Status |
| -----------------------+--------------------+----------------------------+--------------------+--------+
| CORP_GLOBAL_PERIMETER  | Account-Level      | 192.168.0.0/16, 10.0.0.0/8 | 0.0.0.0/0          | ACTIVE |
| ETL_STRICT_POLICY      | User: SERVICE_ETL  | 52.14.88.12/32             | None               | ACTIVE |
| CONTRACTOR_TEMP_POL    | User: VENDOR_ALEX  | 184.22.10.0/24             | None               | EXPIRING|
+---------------------------------------------------------------------------------------------------+
| NETWORK POLICY EDITOR (Selected: CONTRACTOR_TEMP_POL)                                             |
| Allowed IP List (One CIDR per line):                                                              |
| 184.22.10.0/24                                                                                    |
|                                                                                                   |
| Policy Expiration Schedule:                                                                       |
| [x] Set Auto-Expiration Date: [ 2026-09-01 ] (Reverts to global policy upon expiration)            |
|                                                                                                   |
| Attachment Matrix:                                                                                |
| Bound Users: [ VENDOR_ALEX v ]   Bound Roles: [ None v ]                                          |
|                                                                                                   |
| [ APPLY NETWORK POLICY ] [ SIMULATE TRAFFIC ] [ DELETE POLICY ]                                   |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Multi-Scope Network Policy Binding

* Manages policy attachments at **Account-Level** (global fallback), **User-Level** (specific employees/contractors), and **Integration-Level** (SCIM/OAuth endpoints).

### 3.2 Interactive IP Simulator

* Allows admins to type any IP address and select a user/policy to test whether the connection will be `ALLOWED` or `BLOCKED` before applying policy changes to production.

### 3.3 Partner Isolation & Auto-Expiration

* Enforces the principle that third-party contractors must connect from partner networks, not internal VPNs.
* Supports setting auto-expiration timestamps that automatically detach temporary network policies when contractor projects conclude.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Network Policy Object** | `CREATE NETWORK POLICY` | IP Access Lists API (`/ip-access-lists`) | VPC Security Groups / Network ACLs |
| **Scope Binding** | `ALTER ACCOUNT / USER SET NETWORK_POLICY` | Workspace / Account Scope | Elastic Network Interface Binding |
| **Outbound Control** | Network Rules & External Access Integrations | Egress Network Policies | Outbound Security Group Rules |

---

## 5. REST API & Data Schema

```json
{
  "policy_name": "CONTRACTOR_TEMP_POL",
  "scope": "USER",
  "bound_entities": ["VENDOR_ALEX"],
  "allowed_ip_list": ["184.22.10.0/24"],
  "blocked_ip_list": [],
  "expiration_date": "2026-09-01T00:00:00Z"
}

```

---

## 6. Edge Cases & Exception Handling

* **Admin Self-Lockout Safeguard:** Prevents saving a network policy applied to the active admin session if the admin's current client IP address is not explicitly included in the allowed IP list.


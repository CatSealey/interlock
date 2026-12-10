# Specification: Network Perimeter & IP Access Control Tab (Governance Health)

## 1. Executive Overview & Management Pain Points
In cloud data platforms, identity authentication alone is insufficient. Securing access demands strict network boundary controls:
- **Unrestricted Public Access:** Snowflake accounts exposed to the open internet without network policies restricting access to corporate CIDR blocks or VPNs.
- **Unassigned Network Policies:** Creating network policies in Snowflake but failing to assign them to critical roles or users (e.g., service accounts, DBAs).
- **Overly Permissive IP Ranges:** Use of broad CIDR ranges (e.g., `/8` or `/16`) in allowlists, allowing untrusted networks or public cloud spaces access to data warehouses.
- **Stale Partner & VPN IPs:** Legacy IP addresses belonging to former third-party vendors or decommissioned offices lingering in network policy allowlists.

This specification details the **Network Perimeter Tab**, monitoring account and role-level network policy coverage, analyzing allowed IP ranges, and flagging unauthorized access attempts.

---

## 2. Tab Architecture & UI Layout

The Network Perimeter Tab features 4 operational sub-panels:
1. **Network Security & Coverage Summary**: Account-level enforcement status and unshielded identity metrics.
2. **Network Policy Roster & CIDR Analyzer**: Detailed catalog of active network policies and subnet breadth checks.
3. **Unprotected Roles & Service Accounts Queue**: Highlighting roles lacking explicit IP restrictions.
4. **Access Block Log & Anomaly Inspector**: Real-time log of blocked connection attempts from unauthorized IP addresses.

```
+---------------------------------------------------------------------------------------------------+
| [Dormancy Sweeper] [Privilege Footprint] [Future Grants] [Network Perimeter] [Resource Auditor] [Health Dashboard] |
+---------------------------------------------------------------------------------------------------+
| NETWORK SECURITY METRICS                                                                          |
| Account Policy Status: [ ENFORCED ✓ ]   Unprotected High-Privilege Roles: 2 ⚠                    |
| Active Allowlist CIDRs: 18             Broad Ranges (/16 or lower): 1 ⚠                           |
+---------------------------------------------------------------------------------------------------+
| ACTIVE NETWORK POLICIES & ENFORCEMENT                                                             |
| Policy Name         | Applied Scope     | Allowed CIDRs          | Unassigned Roles  | Status    |
| --------------------+-------------------+------------------------+-------------------+---------- |
| CORP_VPN_POLICY     | Account-Level     | 192.168.1.0/24         | None              | ACTIVE    |
| SERVICE_ACCT_POLICY | Role: ROLE_ETL    | 10.0.4.12/32           | ROLE_BI_SERVICE ⚠ | WARNING   |
| PARTNER_POLICY      | User: VENDOR_USER | 52.14.88.0/20 (Broad!) | None              | REVIEW REQ|
+---------------------------------------------------------------------------------------------------+
| UNPROTECTED IDENTITY INSPECTOR (Selected: ROLE_BI_SERVICE)                                        |
| Role Type: Service Principal Account | Authentication: Key-Pair Auth                              |
| Hazard: Service account can authenticate from ANY public IP address.                              |
|                                                                                                   |
| Recommended Remediation:                                                                          |
| Apply SERVICE_ACCT_POLICY to user/role to constrain connection origin.                            |
| DDL: ALTER USER SERVICE_BI_USER SET NETWORK_POLICY = SERVICE_ACCT_POLICY;                         |
|                                                                                                   |
| [ 1-CLICK APPLY POLICY ] [ EXPORT DDL ] [ IGNORE / MARK EXEMPT ]                                  |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

### 3.1 Network Policy Coverage Auditing
- Scans Snowflake account configuration (`SHOW NETWORK POLICIES`) to verify:
  - Account-level network policy is set and active.
  - All administrative roles (`ACCOUNTADMIN`, `SECURITYADMIN`) and service accounts have attached role-level or user-level network policies.

### 3.2 Broad CIDR Range & Stale IP Detection
- Inspects allowlist definitions for unsafe subnets ($/0$ to $/16$).
- Flags IP addresses that have registered zero successful connections over 90 days for removal.

### 3.3 Blocked Access & Location Telemetry
- Ingests `ACCOUNT_USAGE.LOGIN_HISTORY` filtered by error codes indicating network policy blocks (`ERROR_CODE: 390144`).
- Renders geo-location and origin IP details for connection attempts blocked by network perimeter rules.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Network Policy** | `NETWORK POLICY` object | IP Access Lists API | `pg_hba.conf` / Security Groups |
| **Login Telemetry** | `ACCOUNT_USAGE.LOGIN_HISTORY` | Workspace Audit Logs | Host Connection Logs |

---

## 5. REST API & Data Schema

```json
{
  "policy_name": "PARTNER_POLICY",
  "applied_scope": "USER: VENDOR_USER",
  "allowed_ip_list": ["52.14.88.0/20"],
  "contains_broad_range": true,
  "unassigned_high_risk_identities": ["ROLE_BI_SERVICE"],
  "blocked_attempts_last_7d": 14
}
```

---

## 6. Edge Cases & Exception Handling
- **Snowflake Internal / PrivateLink Traffic:** Distinguishes between public internet IPs and internal AWS PrivateLink / Azure Private Link endpoint IPs (`10.x.x.x`) to prevent false positive broad-range alerts.
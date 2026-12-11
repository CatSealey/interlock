# Specification: Login History & Authentication Telemetry Tab (Monitoring)

## 1. Executive Overview & Management Pain Points

Authentication telemetry tracks user access attempts into the database platform. Governing login history presents major challenges:

* **Detecting Brute-Force & Credential Stuffing Attacks:** Identifying repeated failed login attempts across multiple user accounts originating from the same IP address.
* **Geographic Anomaly Detection:** Catching logins from unauthorized countries or impossible travel events (e.g., login from New York followed by login from London 10 minutes later).
* **Service Account Interactive Login Misuse:** Service accounts logging in via interactive web browsers (`SNOWSIGHT`) instead of automated driver connections.
* **High Log Volume Analysis:** Filtering through millions of daily authentication events to pinpoint security threats.

This specification details the **Login History Tab**, analyzing authentication success/failure rates, GeoIP mapping, brute-force detection, and authentication error code profiling.

---

## 2. Tab Architecture & UI Layout

The Login History Tab consists of 4 primary operational zones:

1. **Authentication Telemetry & Error Metrics**: Account-wide login success rate (%), failed logins count, and active locations.
2. **GeoIP & Connection Map Visualizer**: Interactive map showing geographic distribution of incoming connection attempts.
3. **Authentication Log & Error Profiler**: Filterable log of login attempts with error code descriptions.
4. **Brute-Force & Anomaly Inspector Workbench**: Highlighting suspicious IP addresses and repeated failure events.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| AUTHENTICATION TELEMETRY SUMMARY                                                                  |
| Success Rate: 98.4%   Total Logins (24h): 14,200   Failed Logins: 220 ⚠   Blocked IPs: 3       |
| Filter Auth Method: [ ALL v ]   Filter Status: [ Failed Logins Only v ]                           |
+---------------------------------------------------------------------------------------------------+
| AUTHENTICATION EVENT LOG & ERROR PROFILER                                                         |
| Timestamp (UTC)   | User Name   | Auth Method | Client IP     | Error Code / Message     | Status |
| ------------------+-------------+-------------+---------------+--------------------------+--------|
| 2026-08-03 14:12  | J_DOE       | PASSWORD ⚠  | 184.22.10.4   | INCORRECT_PASSWORD (3901)| FAILED ✗|
| 2026-08-03 14:10  | SERVICE_ETL | KEY_PAIR    | 10.0.4.12     | SUCCESS                  | ALLOWED|
| 2026-08-03 13:50  | M_SMITH     | SAML        | 52.14.88.12   | NETWORK_POLICY_BLOCKED   | BLOCKED|
+---------------------------------------------------------------------------------------------------+
| ANOMALY & BRUTE-FORCE INSPECTOR (Selected IP: 184.22.10.4)                                        |
| Hazard: 14 Failed password attempts across 4 distinct usernames in 10 minutes.                   |
| Origin: Public IP (Location: Unknown / Untrusted Hosting Provider).                               |
|                                                                                                   |
| Recommended Remediation:                                                                          |
| Add IP 184.22.10.4 to Network Policy Blocklist.                                                   |
|                                                                                                   |
| [ 1-CLICK BLOCK IP ADDRESS ] [ LOCK TARGET USER ACCOUNTS ] [ EXPORT INCIDENT EVIDENCE ]            |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Account-Wide Authentication Telemetry

* Ingests authentication telemetry using `ACCOUNT_USAGE.LOGIN_HISTORY`.
* Categorizes error codes (e.g., `INCORRECT_PASSWORD`, `USER_DISABLED`, `NETWORK_POLICY_BLOCKED`, `MFA_CANCELLED`).

### 3.2 Brute-Force & Credential Stuffing Detector

* Automatically flags IP addresses registering $>10$ failed login attempts within a 15-minute window.

### 3.3 Interactive GeoIP Origin Map

* Maps client IP origins against GeoIP threat intelligence databases to visualize global connection patterns.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Login Telemetry** | `ACCOUNT_USAGE.LOGIN_HISTORY` | Workspace Audit Logs (`action = 'login'`) | `sys_connection_log` / `pg_authid` |
| **Error Profiling** | `ERROR_CODE` / `ERROR_MESSAGE` | Audit Action Status Codes | Connection Error Status Codes |

---

## 5. REST API & Data Schema

```json
{
  "user_name": "J_DOE",
  "client_ip": "184.22.10.4",
  "auth_method": "PASSWORD",
  "error_code": "3901",
  "error_message": "INCORRECT_PASSWORD",
  "timestamp": "2026-08-03T14:12:00Z",
  "brute_force_flag": true
}

```

---

## 6. Edge Cases & Exception Handling

* **Service Account Password Expiration Floods:** Distinguishes between automated batch service accounts failing continuously due to expired credentials versus malicious external brute-force attacks.


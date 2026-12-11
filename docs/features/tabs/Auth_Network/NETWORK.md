# Specification: Network Explorer Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points
In enterprise database environments, security teams struggle with visual visibility into network traffic and connections:
- **Network Blind Spots:** Cloud data warehouses are accessible over public endpoints or private cloud links (e.g., AWS PrivateLink, Azure Private Link). Security teams often lack visual topology showing which client IPs, subnets, and cloud VPCs are connecting to the database.
- **IP Allowlist Decay:** Over time, static IP allowlists become filled with abandoned corporate VPN ranges, stale vendor IPs, or temporary developer subnets.
- **Overly Broad Subnets:** Admins frequently configure overly permissive CIDR ranges (e.g., `/16` or `/8`) to resolve connection issues, inadvertently opening exposure to multi-tenant cloud environments.
- **Multi-Cloud Horizon:** Different database platforms enforce network rules at different layers (e.g., Snowflake Network Policies, Databricks IP Access Lists, AWS Redshift Security Groups).

This specification details the **Network Explorer Tab**, providing a visual network topology builder, CIDR breadth scanner, traffic pattern analyzer, and stale IP detection engine.

---

## 2. Tab Architecture & UI Layout

The Network Explorer Tab features 4 primary operational zones:
1. **Interactive Network Topology Map**: Dynamic visual graph mapping incoming client IPs/subnets to database endpoints.
2. **Subnet & CIDR Range Inspector**: Detailed classification of allowed CIDR blocks by size and source.
3. **Stale & Unused IP Detection Queue**: Identification of allowlisted IP ranges with zero traffic.
4. **Geography & Anomaly Threat Overlay**: Map view of connection origins and GeoIP risk flags.


```

+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Service Principals] |
+---------------------------------------------------------------------------------------------------+
| NETWORK TOPOLOGY & CONCURRENCY MAP                                                                |
| Database Engine: [ Snowflake (v1) ]   Timeframe: [ Past 24 Hours v ]  Traffic Type: [ All Traffic ]|
|                                                                                                   |
|  [ Corporate VPN ] ----> ( 192.168.1.0/24 ) ----\                                                 |
|                                                  +---> [ Snowflake Prod Engine ] (ALLOWED: 98.2%)  |
|  [ AWS PrivateLink ] --> ( 10.0.4.0/22 ) -------/                                                 |
|                                                                                                   |
|  [ Untrusted IP ] -----> ( 52.14.88.12 ) -------> [ REJECTED BY POLICY: 1.8% ]                    |
+---------------------------------------------------------------------------------------------------+
| CIDR & SUBNET ANALYSIS GRID                                                                       |
| Subnet / CIDR      | Source / Location   | Active Connections | Applied Policy      | Risk Level  |
| -------------------+---------------------+--------------------+---------------------+------------ |
| 192.168.1.0/24     | HQ Corporate VPN    | 1,420 logins       | CORP_DEFAULT_POLICY | LOW         |
| 10.0.4.0/22        | AWS VPC PrivateLink | 8,900 queries      | SERVICE_ACCT_POLICY | LOW         |
| 52.14.88.0/20      | Legacy Third Party  | 0 logins (90 days) | VENDOR_POLICY       | HIGH (STALE)|
+---------------------------------------------------------------------------------------------------+
| SELECTED SUBNET FORENSICS (Selected: 52.14.88.0/20)                                               |
| Status: Active in 1 policy | Flag: Zero traffic in 90 days.                                         |
| Recommendation: Remove inactive CIDR from VENDOR_POLICY to reduce attack surface.                |
| [ 1-CLICK REMOVE CIDR ] [ STAGE DDL ALTERATION ] [ MARK EXEMPT / INTENTIONAL ]                    |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Interactive Network Topology Engine
- Renders visual routing diagrams mapping connection origins (Public IP, Corporate VPN, Cloud VPC Private Link) to database accounts.
- Distinguishes between successful allowed traffic (green) and blocked network policy rejections (red).

### 3.2 Subnet Breadth & Risk Scanner
- Automatically tags CIDR blocks by size (`/32` pinpoint, `/24` office subnet, `/16` or broader = High Risk Alert).
- Flags broad subnets that risk exposing the warehouse to untrusted tenant spaces in public cloud provider networks.

### 3.3 Stale IP Allowlist Purge Engine
- Ingests Snowflake `ACCOUNT_USAGE.LOGIN_HISTORY` (`CLIENT_IP`) and compares executed logins against active network policies.
- Identifies allowlisted IP ranges that have registered 0 connection attempts over 30, 60, or 90 days.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| :--- | :--- | :--- | :--- |
| **Topology Discovery** | `ACCOUNT_USAGE.LOGIN_HISTORY` (`CLIENT_IP`) | System Tables `system.access.audit` | `sys_connection_log` / `pg_stat_activity` |
| **Private Connectivity** | AWS/Azure PrivateLink Endpoints | Private Link / VPC Peering | VPC Endpoints & Security Groups |
| **IP Telemetry** | `SHOW NETWORK POLICIES` | `GET /api/2.0/ip-access-lists` | `describe-cluster-security-groups` |

---

## 5. REST API & Data Schema

```json
{
  "subnet_cidr": "52.14.88.0/20",
  "policy_associations": ["VENDOR_POLICY"],
  "last_active_timestamp": "2026-05-01T10:00:00Z",
  "connection_count_30d": 0,
  "risk_score": "HIGH",
  "risk_reason": "STALE_CIDR_BLOCK"
}

```

---

## 6. Edge Cases & Exception Handling

* **Dynamic Cloud NAT Gateways:** Prevents auto-purging NAT Gateway IPs used by ETL pipelines that run infrequently (e.g., quarterly financial batch runs) by enforcing manual owner tagging.

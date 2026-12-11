# Specification: Executive Governance Health Dashboard Tab

## 1. Executive Overview & Management Pain Points
Chief Information Security Officers (CISOs), Data Governance Officers (DGOs), and Audit Leads require a centralized "single pane of glass" to monitor overall database health, compliance posture, and risk exposure:
- **Fragmented Metrics:** Security teams must navigate multiple sub-tools or run complex manual queries to assess RBAC drift, dormancy, over-privileging, and network policy health.
- **Lack of Executive Scoring:** Absence of a normalized 0-100 Governance Health Score to present to board members or external auditors.
- **No Historical Trend Analysis:** Inability to track whether governance health is improving or degrading over time.
- **Unclear Prioritization:** Security admins struggle to answer: *"What are the top 3 highest-risk items I need to fix today?"*

This specification details the **Executive Governance Health Dashboard Tab**, aggregating findings across all health sub-systems into an overall Health Score, real-time risk summaries, historical trend lines, and prioritized 1-click remediation actions.

---

## 2. Tab Architecture & UI Layout

The Health Dashboard Tab consists of 4 primary operational zones:
1. **Overall Governance Health Scorecard (0-100)**: Composite index with category breakdown bars.
2. **Top Prioritized Action Queue**: High-impact, high-urgency remediation tasks.
3. **Historical Health Score & Drift Trend Graph**: Time-series chart tracking security posture over 30/90/365 days.
4. **Sub-System Status Grid**: Quick status indicators across all health check modules.

```
+---------------------------------------------------------------------------------------------------+
| [Dormancy Sweeper] [Privilege Footprint] [Future Grants] [Network Perimeter] [Resource Auditor] [Health Dashboard] |
+---------------------------------------------------------------------------------------------------+
| OVERALL GOVERNANCE HEALTH SCORE                                                                   |
|                                                                                                   |
|    +-------------------+    RBAC & Drift Score ....... 99/100  ✓                            |
|    |    92 / 100       |    Dormancy Sweeper ......... 88/100  ⚠ (3 stale identities)       |
|    |   STATUS: GOOD    |    Privilege Footprint ...... 74/100  ⚠ (High over-privileging)   |
|    +-------------------+    Future Grants ............ 100/100 ✓                            |
|                             Network Perimeter ........ 95/100  ✓                            |
|                             Resource Auditor ......... 82/100  ⚠ (1 warehouse uncapped)    |
+---------------------------------------------------------------------------------------------------+
| HIGHEST PRIORITY REMEDIATION ACTIONS                                                              |
| Priority | Category           | Severity | Issue Description                   | Quick Action     |
| ---------+--------------------+----------+-------------------------------------+----------------- |
| #1       | Network Perimeter  | CRITICAL | Service account lacking IP policy   | [ APPLY POLICY ] |
| #2       | Resource Auditor   | HIGH     | DEV_WAREHOUSE missing auto-suspend  | [ FIX CONFIG ]   |
| #3       | Privilege Footprint| HIGH     | 2 users holding unused ACCOUNTADMIN | [ DOWNGRADE ]    |
| #4       | Dormancy Sweeper   | MEDIUM   | 3 contractor accounts inactive >60d | [ DISABLE USERS] |
+---------------------------------------------------------------------------------------------------+
| SUB-SYSTEM HEALTH SUMMARY GRID                                                                    |
| Module               | Status | Active Findings | Last Automated Run     | Next Scheduled Run |
| ---------------------+--------+-----------------+------------------------+------------------- |
| RBAC Configuration   | PASS   | 0 Issues        | Today at 06:00 UTC     | Tomorrow 06:00 UTC |
| User Coverage        | WARN   | 2 Unassigned    | Today at 06:00 UTC     | Tomorrow 06:00 UTC |
| Sensitive Protection | WARN   | 2 Unclassified  | Yesterday at 12:00 UTC | Today 12:00 UTC    |
| Auth Compliance      | PASS   | 0 Issues        | Today at 08:00 UTC     | Tomorrow 08:00 UTC |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

### 3.1 Composite Governance Health Score Algorithm
Calculates a unified 0–100 score based on weighted sub-system metrics:
$$\text{Health Score} = \sum_{i=1}^{N} (w_i \times S_i)$$
Where:
- $w_i$ = Weight factor (e.g., RBAC Drift = 20%, Network Perimeter = 20%, Privilege Footprint = 20%, Dormancy = 15%, Resource Auditor = 15%, Future Grants = 10%).
- $S_i$ = Sub-system health score (0–100).

### 3.2 Prioritized Action Queue Engine
- Ranks remediation tasks across all health modules by combining **Risk Severity** (Critical, High, Medium) and **Effort Level** (Automated 1-Click vs Manual Review).

### 3.3 Historical Trend & Drift Graphing
- Tracks daily composite scores over time, allowing compliance leads to correlate drops in health with specific database DDL deployments or access grants.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Health Telemetry** | InterLock Aggregator Engine | InterLock Aggregator Engine | InterLock Aggregator Engine |
| **Executive Reports** | PDF / HTML / Slack Digest | PDF / HTML / Slack Digest | PDF / HTML / Slack Digest |

---

## 5. REST API & Data Schema

```json
{
  "overall_health_score": 92,
  "status": "GOOD",
  "category_scores": {
    "rbac_drift": 99,
    "dormancy": 88,
    "privilege_footprint": 74,
    "future_grants": 100,
    "network_perimeter": 95,
    "resource_auditor": 82
  },
  "top_remediation_actions": [
    {
      "priority": 1,
      "category": "NETWORK_PERIMETER",
      "severity": "CRITICAL",
      "issue": "Service account lacking IP policy",
      "remediation_type": "ONE_CLICK_DDL"
    }
  ]
}
```

---

## 6. Edge Cases & Exception Handling
- **Weighted Score Customization:** Allows CISOs to adjust category weighting based on organizational priorities (e.g., prioritizing Network Perimeter over Resource Costs).
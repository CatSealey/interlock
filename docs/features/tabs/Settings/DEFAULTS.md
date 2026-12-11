# Specification: Platform Governance & Compliance Defaults Settings Tab

## 1. Executive Overview & Management Pain Points
Without standardized default governance policies across the platform, operational teams enforce access rules inconsistently:
- **Inconsistent Inactivity & Dormancy Rules:** One department revokes users after 30 days of inactivity while another allows 180 days, creating audit findings.
- **Missing Notification & Alert Endpoints:** Critical health check failures or SoD violations occurring without alerting security teams due to unconfigured webhooks.
- **Uncontrolled Exception Lifespans:** Temporary SoD or RLS access exceptions granted permanently because no global maximum expiration window was enforced.
- **Compliance Audit Evidence Gaps:** Failing external SOC2/ISO27001 audits due to insufficient audit trail retention for InterLock configuration changes.

This specification details the **Governance & Compliance Defaults Tab**, establishing platform-wide parameters for dormancy thresholds, SoD risk strictness, health check execution schedules, and webhook notification destinations.

---

## 2. Tab Architecture & UI Layout

The Governance Defaults Tab contains 4 key configuration zones:
1. **Global Inactivity & Dormancy Thresholds**: Setting baseline days for user warnings, soft-locks, and hard purges.
2. **Segregation of Duties (SoD) & Exception Rules**: Defining default risk levels and maximum allowed exception durations.
3. **Automated Health Check Schedules**: Managing background audit frequencies (Daily/Weekly/Monthly).
4. **Alerting & Notification Webhook Destinations**: Configuring Slack, MS Teams, PagerDuty, and Email integrations.


```

+---------------------------------------------------------------------------------------------------+
| [Nav Visibility] [SCIM Simulation] [Engine Connections] [Governance Defaults] [Platform RBAC]     |
+---------------------------------------------------------------------------------------------------+
| GLOBAL DORMANCY & LIFECYCLE DEFAULTS                                                              |
| Human User Inactivity Soft-Lock: [ 60 Days v ]    Hard Purge Grace Window: [ 30 Days v ]         |
| Service Account Inactivity Alert: [ 90 Days v ]   Require Manager Sign-Off: [ ENABLED ✓ ]         |
+---------------------------------------------------------------------------------------------------+
| SEGREGATION OF DUTIES (SOD) & EXCEPTION POLICIES                                                  |
| Default SoD Strictness: [ STRICT (Block Violations) v ]                                               |
| Maximum Exception Duration Allowed: [ 90 Days v ] (No permanent exceptions permitted)            |
| Mandatory Exception Business Justification: [ REQUIRED ✓ ]                                        |
+---------------------------------------------------------------------------------------------------+
| HEALTH CHECK SCHEDULES & NOTIFICATION WEBHOOKS                                                    |
| RBAC Drift & SoD Check Schedule: [ Daily at 06:00 UTC v ]                                     |
| Comprehensive Audit Report Schedule: [ Monthly (1st Day at 08:00 UTC) v ]                      |
|                                                                                                   |
| Active Webhook Destinations:                                                                      |
| - Slack: `#sec-ops-alerts` (Trigger: Critical Drift, SoD Violations)                  |
| - PagerDuty: `Data_Gov_OnCall` (Trigger: Production Network Policy Blocks)                   |
|                                                                                                   |
| [ TEST ALL WEBHOOKS ] [ SAVE COMPLIANCE DEFAULTS ]                                               |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Hard Ceiling for Exception Lifespans
- Enforces an un-bypassable platform maximum (e.g., 90 days) for any access exception granted in InterLock.
- Automatically revokes temporary roles or RLS exceptions when the expiration date passes.

### 3.2 Scheduled Automated Health Scans
- Controls cron execution schedules for background workers scanning target engines for RBAC drift, dormant users, or misconfigured virtual warehouses.

### 3.3 Multi-Channel Notification Router
- Routes security events based on severity:
  - **CRITICAL:** Immediate PagerDuty page + Slack channel ping.
  - **WARNING:** Daily digest email + Teams channel notification.
  - **INFO:** In-app notification log.

---

## 4. REST API & Data Schema

```json
{
  "dormancy_defaults": {
    "human_user_soft_lock_days": 60,
    "human_user_purge_days": 90,
    "service_account_alert_days": 90
  },
  "sod_defaults": {
    "enforcement_mode": "STRICT_BLOCK",
    "max_exception_days": 90,
    "require_manager_approval": true
  },
  "health_check_schedules": {
    "rbac_drift_cron": "0 6 * * *",
    "comprehensive_audit_cron": "0 8 1 * *"
  },
  "notification_webhooks": [
    {
      "name": "Slack Security Channel",
      "type": "SLACK",
      "url": "[https://hooks.slack.com/services/T00/B00/X00](https://hooks.slack.com/services/T00/B00/X00)",
      "min_severity": "HIGH"
    }
  ]
}

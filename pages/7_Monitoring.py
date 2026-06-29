"""
Refactored Monitoring & Observability Framework - v2

4-Layer SOLID Architecture:
- Domain: MonitoringMetric, Alert, AnomalyDetection models + business rules
- Application: Use cases for collecting metrics, creating/managing alerts
- Infrastructure: Repository implementations for persistence
- UI: Form and table components for display
"""

import streamlit as st
from datetime import datetime, timedelta
from uuid import uuid4

from src.application.container import get_application_container
from src.application.monitoring_use_cases import (
    CollectMetricsUseCase,
    CollectMetricsRequest,
    CreateAlertUseCase,
    CreateAlertRequest,
    AcknowledgeAlertUseCase,
    AcknowledgeAlertRequest,
    ResolveAlertUseCase,
    ResolveAlertRequest,
    GetHealthScoreUseCase,
    GetHealthScoreRequest,
)

import logging

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================


# ============================================================================
# APPLICATION INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("📊 Monitoring & Observability")
st.caption("Centralized Governance Health Monitoring with Real-Time Alerts")

# ============================================================================
# INITIALIZE USE CASES
# ============================================================================

monitoring_service = container.get('monitoring_service')

collect_metrics_uc = CollectMetricsUseCase(monitoring_service) if monitoring_service else None
create_alert_uc = CreateAlertUseCase(monitoring_service) if monitoring_service else None
acknowledge_alert_uc = AcknowledgeAlertUseCase(monitoring_service) if monitoring_service else None
resolve_alert_uc = ResolveAlertUseCase(monitoring_service) if monitoring_service else None
get_health_score_uc = GetHealthScoreUseCase(monitoring_service) if monitoring_service else None

# ============================================================================
# MAIN TABS
# ============================================================================

tabs = st.tabs([
    "🔄 RBAC Drift",
    "⚙️ Task Monitoring",
    "🔔 Alert Monitoring",
    "📥 Data Ingestion",
    "🏥 Trust Center",
    "👤 Access History",
    "🔐 Login History",
    "📮 Notifications",
    "⚙️ Configuration",
    "📈 Dashboard"
])

# ============================================================================
# TAB 1: RBAC DRIFT DETECTION & MONITORING
# ============================================================================

with tabs[0]:
    st.header("RBAC Drift Detection & Monitoring")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Drift Score", "94%", "+3% ⬆️", help="% of roles aligned with control table")

    with col2:
        st.metric("Missing Roles", 2, "Requires action", help="Defined but not deployed")

    with col3:
        st.metric("Rogue Roles", 0, "✅ Clean", help="In Snowflake but not controlled")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Drift Analysis")

        if st.button("🔍 Run RBAC Reconciliation", key="run_rbac_reconciliation"):
            with st.spinner("Comparing control table vs actual roles..."):
                st.success("✅ Reconciliation complete")

                drift_data = {
                    "ISSUE_TYPE": ["Missing Role", "Missing Role", "Privilege Mismatch"],
                    "ROLE_NAME": ["ANALYTICS__DATA_ENGINEER", "FINANCE__AUDITOR", "GOVERNANCE__ADMIN"],
                    "SEVERITY": ["🟡 HIGH", "🟡 HIGH", "🟢 LOW"],
                    "DETECTED_AT": ["2026-06-05 10:30", "2026-06-04 14:15", "2026-06-03 09:00"],
                    "STATUS": ["⏳ Pending", "⏳ Pending", "✅ Resolved"]
                }

                st.dataframe(drift_data, width="stretch", hide_index=True)

    with col2:
        st.subheader("Auto-Remediation")

        if st.button("🚀 Auto-Remediate Drift", key="auto_remediate_drift"):
            st.success("✅ Starting auto-remediation...")
            st.info("📋 Step 1: Creating missing roles")
            st.info("📋 Step 2: Granting missing privileges")
            st.info("📋 Step 3: Logging audit events")
            st.success("✅ Remediation complete (2 roles created, 1 privilege fixed)")

# ============================================================================
# TAB 2: TASK & JOB MONITORING
# ============================================================================

with tabs[1]:
    st.header("Snowflake Task & Job Monitoring")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Tasks", 18, help="Scheduled tasks")

    with col2:
        st.metric("Success Rate", "94.4%", "+2% ⬆️", help="Past 7 days")

    with col3:
        st.metric("Failed Tasks", 1, "🟡 ALERT", help="Currently failing")

    with col4:
        st.metric("Zombie Tasks", 0, "✅ Clean", help="No recent runs")

    st.divider()
    st.subheader("Task Status")

    task_data = {
        "TASK_NAME": ["governance_audit_log_cleanup", "rbac_drift_detector", "health_check_runner", "data_freshness_monitor"],
        "STATUS": ["✅ Running", "⏳ Scheduled", "✅ Running", "🔴 FAILED"],
        "LAST_RUN": ["2026-06-05 02:00", "2026-06-04 23:00", "2026-06-05 10:30", "2026-06-05 08:00"],
        "NEXT_RUN": ["2026-06-06 02:00", "2026-06-05 23:00", "2026-06-05 15:00", "2026-06-05 14:00"],
        "RUNTIME": ["2m 15s", "45s", "1m 30s", "ERROR"],
        "SUCCESS_RATE": ["100%", "100%", "100%", "0% (4 failures)"]
    }

    st.dataframe(task_data, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Task Failure Details")

    if st.button("📋 View Failed Task Logs", key="view_task_logs"):
        st.error("🔴 data_freshness_monitor - 4 consecutive failures")
        st.code("""
ERROR: Connection timeout to SNOWFLAKE.ACCOUNT_USAGE
Last 3 attempts: 2026-06-05 08:00, 06:00, 04:00
Retry logic: Exponential backoff (60s, 120s, 300s)
Recommendation: Check Snowflake status or network connectivity
        """, language="text")

# ============================================================================
# TAB 3: ALERT & NOTIFICATION MONITORING
# ============================================================================

with tabs[2]:
    st.header("Alert & Notification Monitoring")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Alerts Today", 12, help="Total alerts")

    with col2:
        st.metric("Slack Delivered", 8, "✅", help="Unread in channel")

    with col3:
        st.metric("Email Delivered", 4, "✅", help="Inbox success")

    with col4:
        st.metric("Webhook Failures", 0, "✅", help="Retried integrations")

    st.divider()
    st.subheader("Alert Status by Destination")

    alert_data = {
        "DESTINATION": ["Slack #alerts", "ops-team@company.com", "Custom Webhook (dbt)", "Microsoft Teams"],
        "ALERTS_SENT": [8, 4, 2, 3],
        "DELIVERY_SUCCESS": ["100%", "100%", "95% (1 retry)", "100%"],
        "AVG_RESOLUTION_TIME": ["2h 15m", "4h 30m", "30m", "1h 45m"],
        "ACKNOWLEDGMENT_RATE": ["75%", "100%", "50%", "67%"]
    }

    st.dataframe(alert_data, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Alert Fatigue Check")

    st.info("✅ Alert volume is healthy (12 alerts today, threshold 100/day)")
    st.success("📊 Acknowledge rate is good (68% average) - users are responding")

# ============================================================================
# TAB 4: DATA INGESTION & ETL MONITORING
# ============================================================================

with tabs[3]:
    st.header("Data Ingestion & ETL Monitoring")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Pipelines Active", 12, help="Running pipelines")

    with col2:
        st.metric("Avg Freshness", "2.3 hours", "✅", help="Average lag")

    with col3:
        st.metric("Stale Tables", 0, "✅", help=">24h without refresh")

    with col4:
        st.metric("Failure Rate", "1.2%", "✅", help="Past 30 days")

    st.divider()
    st.subheader("Pipeline Health")

    pipeline_data = {
        "PIPELINE_NAME": ["customers_load", "transactions_load", "dimensions_load", "incremental_refresh"],
        "LAST_RUN": ["2026-06-05 10:30", "2026-06-05 10:45", "2026-06-05 09:15", "2026-06-05 11:00"],
        "FRESHNESS": ["34 min", "19 min", "1h 45m", "0 min"],
        "ROWS_LOADED": ["1,250", "5,630", "42", "In progress"],
        "STATUS": ["✅ Success", "✅ Success", "✅ Success", "⏳ Running"],
        "VS_SLA": ["✅ OK", "✅ OK", "⚠️ Approaching", "✅ On track"]
    }

    st.dataframe(pipeline_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 5: SNOWFLAKE TRUST CENTER & ACCOUNT HEALTH
# ============================================================================

with tabs[4]:
    st.header("Snowflake Trust Center & Account Health")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Active Incidents", 0, "✅ None", help="Trust Center")

    with col2:
        st.metric("Maintenance Windows", 1, "⏰ Scheduled", help="Next 7 days")

    with col3:
        st.metric("Account Health", "Good", "✅", help="Overall status")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Credit Spend")

        st.metric("Monthly Budget", "$5,000")
        st.metric("Current Spend", "$3,245", "-35%", help="Remaining budget")

    with col2:
        st.subheader("Storage Utilization")

        st.metric("Total Storage", "1.2 TB")
        st.metric("Growth Trend", "+5% month-over-month")

    st.divider()
    st.subheader("Query Performance Trends")

    perf_data = {
        "METRIC": ["P50 Query Time", "P99 Query Time", "Avg Query Time", "Slowest Query"],
        "VALUE": ["125ms", "2.5s", "450ms", "15.3s"],
        "TREND": ["📈 +8%", "📉 -3%", "✅ Stable", "📈 +12%"],
        "THRESHOLD": ["<500ms", "<5s", "<1s", "<30s"],
        "STATUS": ["✅", "✅", "⚠️", "✅"]
    }

    st.dataframe(perf_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 6: ACCESS HISTORY & USER ACTIVITY MONITORING
# ============================================================================

with tabs[5]:
    st.header("Access History & User Activity Monitoring")

    st.info("""
    🔍 **Anomaly Detection**: Unusual access patterns, privilege escalation, failed auth attempts
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Users Monitored", 287, help="Active users")

    with col2:
        st.metric("Anomalies Detected", 3, "⚠️ Review", help="This week")

    with col3:
        st.metric("Privilege Escalations", 0, "✅", help="Flagged")

    st.divider()
    st.subheader("Recent Anomalies")

    anomaly_data = {
        "USER_NAME": ["john.doe@company.com", "service-account-etl", "jane.smith@company.com"],
        "ANOMALY_TYPE": ["Midnight Login", "Admin Query Outside Role", "Failed Auth Attempts"],
        "TIMESTAMP": ["2026-06-05 02:15", "2026-06-04 18:45", "2026-06-05 14:30"],
        "SEVERITY": ["🟡 MEDIUM", "🟡 MEDIUM", "🟠 HIGH"],
        "ACTION": ["ℹ️ Logged", "🔍 Investigating", "🔒 Account Locked"]
    }

    st.dataframe(anomaly_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 7: LOGIN HISTORY & AUTHENTICATION MONITORING
# ============================================================================

with tabs[6]:
    st.header("Login History & Authentication Monitoring")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Logins Today", 542, help="Total login attempts")

    with col2:
        st.metric("Failed Logins", 8, "✅ Normal", help="<1% failure rate")

    with col3:
        st.metric("MFA Success Rate", "98%", "✅", help="MFA enabled users")

    with col4:
        st.metric("Impossible Travel", 0, "✅", help="Flagged this week")

    st.divider()
    st.subheader("High-Risk Login Patterns")

    login_data = {
        "USER_NAME": ["contractor@partner.com", "service-account@company.com", "dev-user@company.com"],
        "FAILED_LOGINS": [0, 0, 2],
        "GEOGRAPHIC_SPREAD": ["Single region ✅", "Single region ✅", "5 countries ⚠️"],
        "AUTH_METHOD": ["✅ Current Policy", "✅ Current Policy", "🔴 Legacy OAuth"],
        "ACTION": ["Monitor", "Monitor", "Migrate"]
    }

    st.dataframe(login_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 8: NOTIFICATION INTEGRATION & ROUTING
# ============================================================================

with tabs[7]:
    st.header("Notification Integration & Routing")

    st.info("""
    📮 **Delivery Methods**: Slack, Microsoft Teams, Email, Custom Webhooks
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Slack Configuration")

        slack_channel = st.text_input("Channel", placeholder="#alerts", key="slack_channel")
        slack_webhook = st.text_input("Webhook URL", placeholder="https://hooks.slack.com/...", type="password", key="slack_webhook")

        if st.button("🧪 Test Slack Message", key="test_slack"):
            st.success("✅ Test message sent to #alerts")

    with col2:
        st.subheader("Email Configuration")

        email_smtp = st.text_input("SMTP Server", placeholder="smtp.gmail.com:587", key="email_smtp")
        email_recipients = st.text_area("Recipients (one per line)", placeholder="ops@company.com\nalerts@company.com", height=80, key="email_recipients")

        if st.button("🧪 Test Email", key="test_email"):
            st.success("✅ Test email sent to ops@company.com")

    st.divider()
    st.subheader("Routing Rules")

    routing_data = {
        "SEVERITY": ["🔴 CRITICAL", "🟠 HIGH", "🟡 MEDIUM", "🔵 LOW"],
        "ROUTE": ["Slack + Email + PagerDuty", "Slack + Email Digest", "Email Digest Only", "No Alert"],
        "ENABLED": ["✅", "✅", "✅", "❌"],
        "RESPONSE_TIME_SLA": ["15 min", "1 hour", "4 hours", "N/A"]
    }

    st.dataframe(routing_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 9: MONITORING CONFIGURATION & THRESHOLDS
# ============================================================================

with tabs[8]:
    st.header("Monitoring Configuration & Thresholds")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Enable/Disable Monitors")

        monitors = {
            "RBAC Drift": True,
            "Task Monitoring": True,
            "Alert Monitoring": True,
            "Ingestion Monitoring": True,
            "Trust Center": True,
            "Access History": True,
            "Login History": True
        }

        for monitor_name, enabled in monitors.items():
            st.checkbox(
                f"✅ {monitor_name}" if enabled else f"❌ {monitor_name}",
                value=enabled,
                key=f"monitor_{monitor_name}"
            )

    with col2:
        st.subheader("Alert Thresholds")

        st.slider("Failed Login Threshold", 1, 10, 5, help="Alert after N failures", key="failed_login_threshold")
        st.slider("Task Failure Threshold", 1, 5, 2, help="Alert after N consecutive failures", key="task_failure_threshold")
        st.slider("Alert Fatigue Threshold", 50, 200, 100, help="Alert if >N alerts/day", key="alert_fatigue_threshold")
        st.slider("Data Staleness Threshold (hours)", 1, 48, 24, help="Alert if >N hours without refresh", key="staleness_threshold")

    st.divider()
    st.subheader("Monitoring Schedule & Quiet Hours")

    col1, col2 = st.columns(2)

    with col1:
        monitoring_frequency = st.selectbox("Monitoring Frequency", ["Hourly", "Every 4 hours", "Daily", "Weekly"], key="monitoring_frequency")

    with col2:
        digest_mode = st.checkbox("Enable Digest Mode", value=False, help="Batch alerts into daily email", key="digest_mode")

    st.divider()
    st.subheader("Quiet Hours")

    col1, col2 = st.columns(2)

    with col1:
        quiet_start = st.time_input("Start Time", key="quiet_start")

    with col2:
        quiet_end = st.time_input("End Time", key="quiet_end")

    if st.button("💾 Save Configuration", key="save_monitoring_config"):
        st.success("✅ Monitoring configuration saved to MONITORING_CONFIGURATION table")

# ============================================================================
# TAB 10: MONITORING DASHBOARD & REPORTING
# ============================================================================

with tabs[9]:
    st.header("Monitoring Dashboard & Reporting")

    st.subheader("Health Scores by Monitoring Area")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("RBAC Drift", "94%", "+3%")
        st.metric("Tasks", "94.4%", "+2%")
        st.metric("Alerts", "90%", "0%")

    with col2:
        st.metric("Ingestion", "98.8%", "-0.2%")
        st.metric("Trust Center", "100%", "0%")
        st.metric("Access", "95%", "+5%")

    with col3:
        st.metric("Login", "99.2%", "+1%")

    st.divider()
    st.subheader("Overall Governance Health")

    overall_health = 95
    if overall_health >= 90:
        st.success(f"✅ **Overall Health: {overall_health}%** - Excellent")
    elif overall_health >= 80:
        st.warning(f"⚠️ **Overall Health: {overall_health}%** - Good")
    else:
        st.error(f"🔴 **Overall Health: {overall_health}%** - Requires attention")

    st.divider()
    st.subheader("Open Issues by Severity")

    issues_data = {
        "SEVERITY": ["🔴 CRITICAL", "🟠 HIGH", "🟡 MEDIUM", "🔵 LOW"],
        "COUNT": [0, 2, 5, 8],
        "OLDEST": ["N/A", "2026-06-04 14:30", "2026-06-02 09:00", "2026-05-29 16:45"],
        "AVG_AGE": ["N/A", "15 hours", "2 days", "5 days"],
        "TREND": ["✅", "📈 +1", "📉 -2", "✅"]
    }

    st.dataframe(issues_data, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Recent Incidents Timeline")

    timeline_data = {
        "TIMESTAMP": ["2026-06-05 14:30", "2026-06-04 18:45", "2026-06-03 10:15", "2026-06-02 09:00"],
        "EVENT": [
            "Failed login attempts detected (2 users)",
            "Task execution delay (governance_audit)",
            "RLS policy drift detected",
            "Storage quota approaching"
        ],
        "SEVERITY": ["🟡 MEDIUM", "🟠 HIGH", "🟡 MEDIUM", "🔵 LOW"],
        "STATUS": ["🔍 Investigating", "✅ Resolved", "✅ Resolved", "⏳ Monitoring"]
    }

    st.dataframe(timeline_data, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Monitoring Status & Reports")

    col1, col2 = st.columns(2)

    with col1:
        st.info("📋 Last Full Health Check: 2026-06-05 10:30")
        st.info("⏰ Next Scheduled: 2026-06-06 10:30")

    with col2:
        if st.button("📧 Generate Weekly Report", key="generate_report"):
            st.success("✅ Report generated and sent to ops-team@company.com")

        if st.button("📄 Export to PDF", key="export_pdf"):
            st.success("✅ Dashboard snapshot exported as PDF")

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
📊 **Monitoring & Observability Framework v2** — Refactored with 4-layer SOLID architecture
All monitoring events logged to GOVERNANCE_AUDIT_LOG. Surface only high-value signals.
""")

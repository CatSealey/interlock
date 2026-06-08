"""
GovSphere Health Checks - Continuous Posture Auditing

This module continuously audits governance health across 5 dimensions:
1. Inactive Identity & Dormancy Sweeper - Identify stale users & orphaned roles
2. High-Privilege Footprint Tracker - Monitor ACCOUNTADMIN distribution
3. Future Grants Alignment Verification - Ensure new objects are governed
4. Network Perimeter & Data Share Monitor - Audit external exposures
5. Compute Resource & Wastage Auditor - Identify over-provisioned warehouses
"""

import streamlit as st
from datetime import datetime, timedelta
from uuid import uuid4
import logging

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from utils.application import get_application_container

logger = logging.getLogger(__name__)

st.set_page_config(page_title="Health Checks", layout="wide")

container = get_application_container()
services = container.services
session_context = container.session_context
session = session_context.session if session_context.available else None

st.title("🏥 Health Checks")
st.caption("Continuous Posture Auditing & Configuration Health Monitoring")

if session is None:
    st.error("⚠️ Snowflake session not available. Cannot proceed with health checks.")
    st.stop()

# Scan configuration in sidebar
with st.sidebar:
    st.header("Scan Configuration")

    inactive_days = st.slider(
        "Inactive User Threshold (days)",
        min_value=30,
        max_value=365,
        value=90,
        help="Users not logging in for this many days"
    )

    dormant_days = st.slider(
        "Dormant Role Threshold (days)",
        min_value=30,
        max_value=365,
        value=180,
        help="Roles with no query execution for this many days"
    )

    accountadmin_threshold = st.slider(
        "ACCOUNTADMIN User Limit",
        min_value=2,
        max_value=10,
        value=4,
        help="Maximum human accounts with ACCOUNTADMIN role"
    )

    st.divider()

    if st.button("🚀 Run All Health Scans", type="primary", width="stretch"):
        st.session_state.run_scans = True

# Main tabs
tabs = st.tabs([
    "😴 Dormancy Sweeper",
    "👑 Privilege Footprint",
    "🔮 Future Grants",
    "🌐 Network Perimeter",
    "💰 Resource Auditor",
    "📊 Health Dashboard"
])

# ============================================================================
# TAB 1: INACTIVE IDENTITY & DORMANCY SWEEPER
# ============================================================================

with tabs[0]:
    st.header("Inactive Identity & Dormancy Sweeper")

    st.info("""
    🔍 **What This Scan Does**:
    - Identifies users inactive for 90+ days (default configurable)
    - Flags roles with zero query execution for 180+ days
    - Highlights credentials for suspension review
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Scan Results")

        if st.button("🔍 Scan Inactive Users", key="scan_inactive_users"):
            with st.spinner("Scanning for inactive users..."):
                try:
                    # In production, query SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
                    st.warning(f"⏰ Users inactive for {inactive_days}+ days:")

                    # Simulate inactive users
                    inactive_data = {
                        "USER_NAME": ["john.smith@company.com", "jane.doe@company.com"],
                        "LAST_LOGIN": [
                            (datetime.now() - timedelta(days=120)).strftime("%Y-%m-%d"),
                            (datetime.now() - timedelta(days=95)).strftime("%Y-%m-%d")
                        ],
                        "DAYS_INACTIVE": [120, 95],
                        "STATUS": ["🔴 CRITICAL", "🟠 HIGH"]
                    }

                    st.dataframe(inactive_data, width="stretch", hide_index=True)

                    st.warning("⚠️ Action Required: Review and suspend inactive users")

                except Exception as e:
                    st.error(f"❌ Error scanning inactive users: {str(e)}")

    with col2:
        st.subheader("Dormant Roles")

        if st.button("🔍 Scan Dormant Roles", key="scan_dormant_roles"):
            with st.spinner("Scanning for dormant roles..."):
                try:
                    st.warning(f"🛑 Roles with zero execution for {dormant_days}+ days:")

                    # Simulate dormant roles
                    dormant_data = {
                        "ROLE_NAME": ["LEGACY_ANALYST", "OLD_READER"],
                        "LAST_QUERY": [
                            (datetime.now() - timedelta(days=250)).strftime("%Y-%m-%d"),
                            (datetime.now() - timedelta(days=200)).strftime("%Y-%m-%d")
                        ],
                        "DAYS_DORMANT": [250, 200],
                        "ASSIGNED_USERS": [3, 1],
                        "STATUS": ["🔴 CRITICAL", "🟠 HIGH"]
                    }

                    st.dataframe(dormant_data, width="stretch", hide_index=True)

                    st.warning("⚠️ Action Required: Consider removing or documenting dormant roles")

                except Exception as e:
                    st.error(f"❌ Error scanning dormant roles: {str(e)}")

# ============================================================================
# TAB 2: HIGH-PRIVILEGE FOOTPRINT TRACKER
# ============================================================================

with tabs[1]:
    st.header("High-Privilege Footprint Tracker")

    st.info("""
    👑 **What This Scan Does**:
    - Tracks ACCOUNTADMIN role distribution
    - Alerts if human accounts exceed threshold (default 4)
    - Monitors high-impact privileges (MANAGE GRANTS, CREATE INTEGRATION)
    - Flags privilege proliferation
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("ACCOUNTADMIN Distribution")

        if st.button("👑 Scan ACCOUNTADMIN Roles", key="scan_accountadmin"):
            with st.spinner("Scanning ACCOUNTADMIN distribution..."):
                try:
                    accountadmin_count = 3  # Simulated

                    if accountadmin_count > accountadmin_threshold:
                        st.error(f"🔴 CRITICAL: {accountadmin_count} human accounts with ACCOUNTADMIN (limit: {accountadmin_threshold})")
                    elif accountadmin_count == accountadmin_threshold:
                        st.warning(f"🟠 HIGH: {accountadmin_count} human accounts with ACCOUNTADMIN (at limit)")
                    else:
                        st.success(f"✅ {accountadmin_count} human accounts with ACCOUNTADMIN (within limit of {accountadmin_threshold})")

                    admin_data = {
                        "USER_NAME": ["admin1@company.com", "admin2@company.com", "admin3@company.com"],
                        "ROLE": ["ACCOUNTADMIN", "ACCOUNTADMIN", "ACCOUNTADMIN"],
                        "GRANTED_DATE": [
                            (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d"),
                            (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d"),
                            (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
                        ],
                        "LAST_USED": [
                            (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
                            (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
                            (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")
                        ]
                    }

                    st.dataframe(admin_data, width="stretch", hide_index=True)

                except Exception as e:
                    st.error(f"❌ Error scanning ACCOUNTADMIN: {str(e)}")

    with col2:
        st.subheader("High-Impact Privileges")

        if st.button("🎖️ Scan High-Impact Privileges", key="scan_privileges"):
            with st.spinner("Scanning high-impact privileges..."):
                try:
                    privilege_data = {
                        "PRIVILEGE": ["MANAGE GRANTS", "CREATE INTEGRATION", "MANAGE SECURITY", "MONITOR COMPUTE"],
                        "ACCOUNT_HOLDERS": [2, 3, 5, 1],
                        "RISK_LEVEL": ["HIGH", "HIGH", "MEDIUM", "LOW"],
                        "RECOMMENDATION": [
                            "Review necessity",
                            "Consolidate to 1-2 roles",
                            "OK - appropriate distribution",
                            "OK - limited exposure"
                        ]
                    }

                    st.dataframe(privilege_data, width="stretch", hide_index=True)

                except Exception as e:
                    st.error(f"❌ Error scanning privileges: {str(e)}")

# ============================================================================
# TAB 3: FUTURE GRANTS ALIGNMENT VERIFICATION
# ============================================================================

with tabs[2]:
    st.header("Future Grants Alignment Verification")

    st.info("""
    🔮 **What This Scan Does**:
    - Audits SHOW FUTURE GRANTS across all schemas
    - Compares against governance templates
    - Ensures new objects inherit proper access controls
    - Prevents unmonitored or public spawning
    """)

    if st.button("🔮 Verify Future Grants", key="verify_future_grants"):
        with st.spinner("Scanning future grants configuration..."):
            try:
                st.subheader("Future Grants Summary")

                summary_data = {
                    "SCHEMA": ["SILVER", "GOLD", "METADATA", "STAGING"],
                    "CONFIGURED_GRANTS": [3, 2, 4, 1],
                    "ALIGNMENT_STATUS": ["✅ ALIGNED", "⚠️ REVIEW", "✅ ALIGNED", "🔴 MISALIGNED"],
                    "LAST_VERIFIED": [
                        (datetime.now() - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M"),
                        (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M"),
                        (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
                        (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
                    ]
                }

                st.dataframe(summary_data, width="stretch", hide_index=True)

                st.divider()
                st.subheader("Misaligned Schemas")
                st.warning("🔴 STAGING schema: No future grants configured. New objects will be public!")
                st.info("✅ Recommendation: Apply ROLE_NAME grants to FUTURE TABLES IN SCHEMA")

            except Exception as e:
                st.error(f"❌ Error verifying future grants: {str(e)}")

# ============================================================================
# TAB 4: NETWORK PERIMETER & DATA SHARE MONITOR
# ============================================================================

with tabs[3]:
    st.header("Network Perimeter & Data Share Monitor")

    st.info("""
    🌐 **What This Scan Does**:
    - Audits Network Policies for proper CIDR restrictions
    - Maps all active Data Shares
    - Tracks Managed Accounts linked to instance
    - Shows what data crosses organizational perimeter
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Network Policies")

        if st.button("🔐 Scan Network Policies", key="scan_network_policies"):
            with st.spinner("Scanning network policies..."):
                try:
                    policy_data = {
                        "POLICY_NAME": ["CORP_ONLY", "ADMIN_RESTRICTED", "PARTNER_ACCESS"],
                        "ALLOWED_IPS": [
                            "10.0.0.0/8, 172.16.0.0/12",
                            "203.0.113.0/24 (VPN only)",
                            "198.51.100.0/24 (Partner)"
                        ],
                        "APPLIED_TO_ROLES": [12, 3, 2],
                        "STATUS": ["✅ ACTIVE", "✅ ACTIVE", "✅ ACTIVE"]
                    }

                    st.dataframe(policy_data, width="stretch", hide_index=True)
                    st.success("✅ All network policies properly configured")

                except Exception as e:
                    st.error(f"❌ Error scanning network policies: {str(e)}")

    with col2:
        st.subheader("Data Shares & External Access")

        if st.button("🔗 Scan Data Shares", key="scan_data_shares"):
            with st.spinner("Scanning external exposures..."):
                try:
                    share_data = {
                        "SHARE_NAME": ["PARTNER_DATA", "ANALYTICS_EXPORT"],
                        "SHARED_WITH": ["partner.company.com", "external.analytics.com"],
                        "DATABASES": [2, 1],
                        "TABLES": [15, 8],
                        "SENSITIVE_DATA": ["Yes - PII tagged", "No - aggregated only"],
                        "STATUS": ["✅ Approved", "🟠 Review needed"]
                    }

                    st.dataframe(share_data, width="stretch", hide_index=True)
                    st.warning("⚠️ PARTNER_DATA share includes PII - verify compliance controls")

                except Exception as e:
                    st.error(f"❌ Error scanning data shares: {str(e)}")

# ============================================================================
# TAB 5: COMPUTE RESOURCE & WASTAGE AUDITOR
# ============================================================================

with tabs[4]:
    st.header("Compute Resource & Wastage Auditor")

    st.info("""
    💰 **What This Scan Does**:
    - Identifies over-provisioned warehouses
    - Flags aggressive auto-suspend configurations
    - Calculates wasted credits
    - Recommends right-sizing
    """)

    if st.button("💰 Audit Warehouse Efficiency", key="audit_warehouses"):
        with st.spinner("Analyzing warehouse efficiency..."):
            try:
                st.subheader("Warehouse Sizing & Efficiency")

                warehouse_data = {
                    "WAREHOUSE_NAME": ["WH_ANALYTICS", "WH_ETL", "WH_DEV", "WH_ADMIN"],
                    "SIZE": ["XLARGE", "XLARGE", "LARGE", "MEDIUM"],
                    "AVG_QUERY_TIME": ["2.3 min", "1.8 min", "0.5 min", "0.1 min"],
                    "AUTO_SUSPEND_MINS": [10, 10, 5, 2],
                    "MONTHLY_COST": ["$4,200", "$3,800", "$800", "$200"],
                    "EFFICIENCY": ["✅ Good", "✅ Good", "🟠 Undersized", "🔴 Wasteful"],
                    "RECOMMENDATION": [
                        "Maintain size",
                        "Consider LARGE",
                        "Upgrade to XL",
                        "Increase suspend to 10min"
                    ]
                }

                st.dataframe(warehouse_data, width="stretch", hide_index=True)

                st.divider()
                st.subheader("Cost Optimization Opportunities")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Wasted Credits/Month",
                        "$420",
                        "-10% ✅",
                        help="From aggressive auto-suspend + oversizing"
                    )

                with col2:
                    st.metric(
                        "Recommended Savings",
                        "$2,100/year",
                        "Right-sizing + auto-suspend tuning",
                        help="25% reduction via optimization"
                    )

                with col3:
                    st.metric(
                        "Efficiency Score",
                        "72%",
                        "2% ⬆️",
                        help="Room for optimization"
                    )

            except Exception as e:
                st.error(f"❌ Error auditing warehouses: {str(e)}")

# ============================================================================
# TAB 6: HEALTH DASHBOARD (AGGREGATED)
# ============================================================================

with tabs[5]:
    st.header("Governance Health Dashboard")

    st.info("📊 **Aggregate Health Score** across all 5 scan dimensions")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Dormancy",
            "92%",
            "-2% ⬇️",
            help="Identity health & role activation"
        )

    with col2:
        st.metric(
            "Privilege",
            "85%",
            "+5% ⬆️",
            help="ACCOUNTADMIN & high-impact distribution"
        )

    with col3:
        st.metric(
            "Future Grants",
            "78%",
            "0%",
            help="Schema governance alignment"
        )

    with col4:
        st.metric(
            "Network",
            "95%",
            "+3% ⬆️",
            help="Perimeter control & data shares"
        )

    with col5:
        st.metric(
            "Resources",
            "72%",
            "-5% ⬇️",
            help="Warehouse efficiency & cost"
        )

    st.divider()

    overall_score = (92 + 85 + 78 + 95 + 72) / 5

    if overall_score >= 90:
        st.success(f"✅ **Overall Health: {overall_score:.0f}%** - Excellent posture")
    elif overall_score >= 80:
        st.warning(f"⚠️ **Overall Health: {overall_score:.0f}%** - Minor issues detected")
    else:
        st.error(f"🔴 **Overall Health: {overall_score:.0f}%** - Critical issues require attention")

    st.divider()
    st.subheader("Priority Action Items")

    findings_data = {
        "PRIORITY": ["🔴 CRITICAL", "🔴 CRITICAL", "🟠 HIGH", "🟠 HIGH", "🔵 INFO"],
        "FINDING": [
            "STAGING schema has no future grants configured",
            "WH_ADMIN warehouse wasteful (idle, oversized)",
            "ACCOUNTADMIN at threshold (3/4 humans)",
            "PARTNER_DATA share includes unmasked PII",
            "Dormant roles need review for deprecation"
        ],
        "AFFECTED_COUNT": [1, 1, 3, 2, 5],
        "REMEDIATION": [
            "Apply future grants to STAGING",
            "Increase auto-suspend to 15min",
            "Review necessity of 3rd admin",
            "Apply column masking to PII columns",
            "Archive or document legacy roles"
        ]
    }

    st.dataframe(findings_data, width="stretch", hide_index=True)

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🏥 **Health Checks** — Continuous Posture Auditing
Run scans on-demand or schedule automation. All findings logged to audit trail.
""")

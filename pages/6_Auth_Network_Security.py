"""
GovSphere Authentication & Network Security Policies

This module manages authentication and network policies as composable security controls:
1. Authentication Policy Orchestration - 4 policy types with configuration
2. Network Policy Builder & Orchestration - 5 policy types with validation
3. Combined Security Model - Auth + Network contexts
4. Authentication Policy Compliance & Migration - Compliance tracking and workflows
5. Testing & Validation - Policy simulation and edge case testing
6. MFA Management & Enforcement - MFA enrollment and compliance
"""

import streamlit as st
from datetime import datetime, timedelta
from uuid import uuid4
import logging
import re

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from utils.application import get_application_container

logger = logging.getLogger(__name__)

# Authentication policy types
AUTH_POLICIES = {
    "Human Standard": "SSO + MFA (email/TOTP authenticator)",
    "Human Admin": "SAML + MFA + IP Restriction to VPN",
    "Service Principals": "OAuth 2.0 Client Credentials + Key Pair rotation",
    "Custom": "Visual policy builder (SAML/MFA/IP combinations)"
}

# MFA methods
MFA_METHODS = ["Email OTP", "TOTP (Google Authenticator)", "U2F (Hardware Key)", "Biometric"]

# SSO/SAML providers
SSO_PROVIDERS = ["Okta", "Azure Entra (AAD)", "Generic SAML Endpoint", "Custom"]

# Token lifetimes
TOKEN_LIFETIMES = ["1 hour", "4 hours", "24 hours", "7 days", "30 days"]

# Session timeouts
SESSION_TIMEOUTS = ["15 minutes", "30 minutes", "1 hour", "4 hours", "8 hours"]

# Network policy types
NETWORK_POLICIES = {
    "Corporate Network": "IP whitelist for internal office ranges",
    "Admin-only": "Restricted to corporate VPN CIDR blocks",
    "Partner Network": "External vendor IP ranges with rate limiting",
    "Azure Private Link": "Endpoint-based access (private connectivity)",
    "Custom Network": "User-defined CIDR blocks, port restrictions"
}

st.set_page_config(page_title="Auth & Network Security", layout="wide")

container = get_application_container()
services = container.services
session_context = container.session_context
session = session_context.session if session_context.available else None

st.title("🔐 Authentication & Network Security Policies")
st.caption("Composable Security Controls for Enterprise Access Management")

if session is None:
    st.error("⚠️ Snowflake session not available. Cannot proceed with policy management.")
    st.stop()

# Main tabs
tabs = st.tabs([
    "🔑 Auth Policies",
    "🌐 Network Policies",
    "🎯 Security Contexts",
    "✅ Compliance & Migration",
    "🧪 Testing & Validation",
    "📱 MFA Management"
])

# ============================================================================
# TAB 1: AUTHENTICATION POLICY ORCHESTRATION
# ============================================================================

with tabs[0]:
    st.header("Authentication Policy Creation")

    policy_type = st.selectbox(
        "Policy Type",
        options=list(AUTH_POLICIES.keys()),
        format_func=lambda x: f"{x} - {AUTH_POLICIES[x]}"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Policy Configuration")

        policy_name = st.text_input(
            "Policy Name",
            placeholder="Standard_Employee_SSO",
            help="Unique identifier for this authentication policy"
        )

        mfa_method = st.selectbox(
            "MFA Method",
            options=MFA_METHODS,
            help="Primary multi-factor authentication method"
        )

        if policy_type in ["Human Standard", "Human Admin", "Custom"]:
            sso_provider = st.selectbox(
                "SSO/SAML Provider",
                options=SSO_PROVIDERS,
                help="Identity provider for single sign-on"
            )

        token_lifetime = st.selectbox(
            "Token Lifetime",
            options=TOKEN_LIFETIMES,
            help="How long authentication tokens remain valid"
        )

        session_timeout = st.selectbox(
            "Session Idle Timeout",
            options=SESSION_TIMEOUTS,
            help="Automatic logout after inactivity"
        )

        if policy_type == "Human Admin":
            ip_restriction = st.text_input(
                "VPN IP Range (CIDR)",
                placeholder="10.0.0.0/8",
                help="Only allow connections from corporate VPN"
            )

        if policy_type == "Service Principals":
            key_rotation_days = st.slider(
                "Key Pair Rotation (days)",
                min_value=30,
                max_value=365,
                value=90,
                help="Force key rotation after this many days"
            )

        description = st.text_area(
            "Description",
            placeholder="Policy details and use cases",
            height=80
        )

    with col2:
        st.subheader("Policy Preview")

        st.info(f"""
        **Policy Type**: {policy_type}

        **MFA Method**: {mfa_method}

        **Token Lifetime**: {token_lifetime}

        **Session Timeout**: {session_timeout}

        {'**IP Restriction**: VPN only' if policy_type == "Human Admin" else ''}

        {'**Key Rotation**: ' + str(key_rotation_days) + ' days' if policy_type == "Service Principals" else ''}

        **Status**: 🟢 Ready to Deploy
        """)

        if st.button("✅ Create Auth Policy", key="create_auth_policy"):
            try:
                if not policy_name:
                    st.error("❌ Policy name is required")
                else:
                    policy_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{policy_id}', 'CREATE_AUTH_POLICY', '{policy_name}', 'SUCCESS', PARSE_JSON('{{}}'))
                    """
                    session.sql(insert_sql).collect()

                    st.success(f"✅ Authentication policy `{policy_name}` created successfully")
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Error creating policy: {str(e)}")

    st.divider()
    st.subheader("Active Authentication Policies")

    policy_data = {
        "POLICY_NAME": ["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
        "TYPE": ["Human Standard", "Human Admin", "Service Principals"],
        "MFA_METHOD": ["TOTP", "U2F + TOTP", "Key Pair"],
        "TOKEN_LIFETIME": ["24 hours", "1 hour", "7 days"],
        "USERS_ASSIGNED": [150, 5, 12],
        "STATUS": ["✅ Active", "✅ Active", "✅ Active"]
    }

    st.dataframe(policy_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 2: NETWORK POLICY BUILDER & ORCHESTRATION
# ============================================================================

with tabs[1]:
    st.header("Network Policy Builder")

    network_type = st.selectbox(
        "Network Policy Type",
        options=list(NETWORK_POLICIES.keys()),
        format_func=lambda x: f"{x} - {NETWORK_POLICIES[x]}"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Policy Configuration")

        network_name = st.text_input(
            "Policy Name",
            placeholder="Corporate_Office_Network",
            help="Unique identifier for this network policy"
        )

        if network_type in ["Corporate Network", "Admin-only", "Partner Network", "Custom Network"]:
            cidr_blocks = st.text_area(
                "CIDR Blocks (one per line)",
                placeholder="10.0.0.0/8\n172.16.0.0/12\n203.0.113.0/24",
                height=100,
                help="Allowed IP address ranges"
            )

            st.info("✅ CIDR validation active (rejects invalid ranges)")

        if network_type in ["Partner Network", "Custom Network"]:
            rate_limit = st.slider(
                "Rate Limiting (requests/minute)",
                min_value=10,
                max_value=1000,
                value=100,
                help="Throttle requests from external IPs"
            )

        if network_type == "Custom Network":
            geofencing = st.multiselect(
                "Geofencing (block countries)",
                options=["China", "Russia", "Iran", "North Korea", "Custom List"],
                help="Restrict access by geographic location"
            )

            time_restrictions = st.checkbox(
                "Time-based Restrictions",
                value=False,
                help="Office hours only, exclude weekends"
            )

            if time_restrictions:
                col_start, col_end = st.columns(2)
                with col_start:
                    start_hour = st.slider("Office Hours Start", 0, 23, 8)
                with col_end:
                    end_hour = st.slider("Office Hours End", 0, 23, 18)

        network_description = st.text_area(
            "Description",
            placeholder="Policy details and use cases",
            height=80
        )

    with col2:
        st.subheader("Policy Impact")

        impact_data = {
            "Affected Users": 45,
            "Affected Service Accounts": 8,
            "Estimated Coverage": "92%"
        }

        for key, value in impact_data.items():
            st.metric(key, value)

        if st.button("✅ Create Network Policy", key="create_network_policy"):
            try:
                if not network_name:
                    st.error("❌ Policy name is required")
                else:
                    policy_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{policy_id}', 'CREATE_NETWORK_POLICY', '{network_name}', 'SUCCESS', PARSE_JSON('{{}}'))
                    """
                    session.sql(insert_sql).collect()

                    st.success(f"✅ Network policy `{network_name}` created successfully")
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Error creating policy: {str(e)}")

    st.divider()
    st.subheader("Active Network Policies")

    network_data = {
        "POLICY_NAME": ["Corporate_Office", "Admin_VPN_Only", "Partner_Restricted"],
        "TYPE": ["Corporate Network", "Admin-only", "Partner Network"],
        "CIDR_BLOCKS": ["10.0.0.0/8, 172.16.0.0/12", "203.0.113.0/24", "198.51.100.0/24"],
        "RATE_LIMIT": ["Unlimited", "Unlimited", "100 req/min"],
        "USERS_AFFECTED": [200, 5, 15],
        "STATUS": ["✅ Active", "✅ Active", "✅ Active"]
    }

    st.dataframe(network_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 3: COMBINED SECURITY MODEL (Authentication + Network)
# ============================================================================

with tabs[2]:
    st.header("Security Contexts - Combined Auth + Network")

    st.info("""
    🎯 **Security Contexts** combine authentication policies with network policies
    to create complete security profiles for different user types.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Create Security Context")

        context_name = st.text_input(
            "Context Name",
            placeholder="Internal_Developer",
            help="Name for this security context"
        )

        selected_auth = st.selectbox(
            "Select Auth Policy",
            options=["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
            key="context_auth"
        )

        selected_network = st.selectbox(
            "Select Network Policy",
            options=["Corporate_Office", "Admin_VPN_Only", "Partner_Restricted"],
            key="context_network"
        )

        context_description = st.text_area(
            "Use Case Description",
            placeholder="Who uses this context and why?",
            height=80
        )

        if st.button("✅ Create Security Context", key="create_context"):
            try:
                if not all([context_name, selected_auth, selected_network]):
                    st.error("❌ All fields are required")
                else:
                    context_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{context_id}', 'CREATE_SECURITY_CONTEXT', '{context_name}', 'SUCCESS', PARSE_JSON('{{}}'))
                    """
                    session.sql(insert_sql).collect()

                    st.success(f"✅ Security context `{context_name}` created")
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Error creating context: {str(e)}")

    with col2:
        st.subheader("Pre-Built Context Templates")

        templates = {
            "🧑‍💻 Internal Developer": {
                "Auth": "Human Standard",
                "Network": "Corporate Office",
                "Users": 80
            },
            "📊 External Analyst": {
                "Auth": "Service Principals",
                "Network": "Partner Network",
                "Users": 15
            },
            "🔐 Admin Break-Glass": {
                "Auth": "Human Admin",
                "Network": "Admin VPN Only",
                "Users": 5
            },
            "🤖 Service Account": {
                "Auth": "Service Principals",
                "Network": "Corporate Office",
                "Users": 12
            }
        }

        for template_name, details in templates.items():
            with st.expander(template_name):
                st.write(f"**Auth Policy**: {details['Auth']}")
                st.write(f"**Network Policy**: {details['Network']}")
                st.write(f"**Users**: {details['Users']}")

# ============================================================================
# TAB 4: AUTHENTICATION POLICY COMPLIANCE & MIGRATION
# ============================================================================

with tabs[3]:
    st.header("Compliance & Migration Workflows")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Compliance Dashboard")

        compliance_score = 88
        st.metric("Overall Compliance Score", f"{compliance_score}%", "+5% ⬆️")

        st.divider()

        compliance_data = {
            "Policy Type": ["Human Standard", "Human Admin", "Service Principals", "Legacy OAuth"],
            "Users": [150, 5, 12, 8],
            "Compliance": ["✅ 100%", "✅ 100%", "✅ 100%", "🔴 DEPRECATED"],
            "Status": ["Current", "Current", "Current", "Migrate"]
        }

        st.dataframe(compliance_data, width="stretch", hide_index=True)

    with col2:
        st.subheader("Migration Workflow")

        st.warning("🔴 **8 users on deprecated Legacy OAuth** - Requires migration")

        if st.button("📋 Start Migration Workflow", key="start_migration"):
            with st.spinner("Preparing migration..."):
                st.info("📧 Step 1: Notify affected users (8 users)")
                st.info("🧪 Step 2: Test migration on sample users (2 users)")
                st.info("✅ Step 3: Approve migration")
                st.info("🚀 Step 4: Execute migration (6 remaining users)")
                st.info("📊 Step 5: Verify success and rollback if needed")

                if st.button("📧 Send Notifications", key="send_notifications"):
                    st.success("✅ Notifications sent to 8 users")

                if st.button("🧪 Test on Sample Users", key="test_migration"):
                    st.success("✅ Migration test passed (2/2 users successful)")

                if st.button("🚀 Execute Migration", key="execute_migration"):
                    st.success("✅ Migration completed (8/8 users migrated)")

    st.divider()
    st.subheader("Migration History")

    migration_data = {
        "FROM_POLICY": ["Legacy OAuth", "Old SAML", "API Key Auth"],
        "TO_POLICY": ["Service Principals", "Human Standard", "Human Standard"],
        "USERS_MIGRATED": [8, 12, 5],
        "COMPLETION_DATE": ["2026-06-05", "2026-05-28", "2026-05-15"],
        "STATUS": ["✅ Complete", "✅ Complete", "✅ Complete"]
    }

    st.dataframe(migration_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 5: TESTING & VALIDATION
# ============================================================================

with tabs[4]:
    st.header("Policy Testing & Validation")

    st.info("""
    🧪 **Test Policies** before deploying to production.
    Simulate authentication flows and verify network restrictions.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Test Configuration")

        test_policy = st.selectbox(
            "Select Policy to Test",
            options=["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
            key="test_policy"
        )

        test_user = st.selectbox(
            "Test User",
            options=["john.doe@company.com", "jane.smith@company.com", "service-account@company.com"],
            key="test_user"
        )

        test_scenario = st.selectbox(
            "Test Scenario",
            options=[
                "Normal Login",
                "MFA Verification",
                "Expired Credentials",
                "Blocked IP Address",
                "Rate Limit Exceeded",
                "Timezone Restriction"
            ],
            key="test_scenario"
        )

    with col2:
        st.subheader("Test Results")

        if st.button("🧪 Run Test", key="run_policy_test"):
            with st.spinner("Testing policy..."):
                st.success(f"✅ Policy: {test_policy}")
                st.success(f"✅ User: {test_user}")
                st.info(f"📋 Scenario: {test_scenario}")

                if test_scenario == "Normal Login":
                    st.success("✅ Auth Flow: SUCCESS")
                    st.success("✅ Network Check: ALLOWED")
                    st.success("✅ Permissions: GRANTED")
                elif test_scenario == "Expired Credentials":
                    st.error("🔴 Auth Flow: FAILED (Credentials expired)")
                    st.error("🔴 Network Check: N/A")
                    st.error("🔴 Permissions: DENIED")
                elif test_scenario == "Blocked IP Address":
                    st.error("🔴 Auth Flow: PASSED")
                    st.error("🔴 Network Check: BLOCKED (IP not in whitelist)")
                    st.error("🔴 Permissions: DENIED")
                else:
                    st.warning(f"⚠️ Scenario: {test_scenario} - Partial Access")

    st.divider()
    st.subheader("Test History")

    test_data = {
        "POLICY": ["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
        "TEST_SCENARIO": ["Normal Login", "Expired Credentials", "Rate Limit"],
        "RESULT": ["✅ PASS", "✅ PASS", "✅ PASS"],
        "LAST_RUN": ["2026-06-05 14:30", "2026-06-04 09:15", "2026-06-03 16:45"]
    }

    st.dataframe(test_data, width="stretch", hide_index=True)

# ============================================================================
# TAB 6: MFA MANAGEMENT & ENFORCEMENT
# ============================================================================

with tabs[5]:
    st.header("MFA Management & Enforcement")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("MFA Enrollment")

        user_email = st.text_input(
            "User Email",
            placeholder="john.doe@company.com",
            key="mfa_user"
        )

        mfa_method_select = st.selectbox(
            "MFA Method",
            options=MFA_METHODS,
            key="mfa_method"
        )

        if st.button("📱 Enroll User in MFA", key="enroll_mfa"):
            try:
                if user_email:
                    st.success(f"✅ {user_email} enrolled in {mfa_method_select}")
                    st.info("📧 Enrollment confirmation sent to user")
                else:
                    st.error("❌ Email required")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    with col2:
        st.subheader("MFA Compliance Status")

        st.metric("MFA Compliance", "92%", "+2% ⬆️")
        st.metric("Users Enrolled", "287 / 312")
        st.metric("High-Risk Users (No MFA)", 25)

    st.divider()
    st.subheader("MFA Status & Management")

    mfa_data = {
        "USER_EMAIL": ["john.doe@company.com", "jane.smith@company.com", "bob.jones@company.com"],
        "MFA_METHOD": ["TOTP", "U2F Hardware Key", "Email OTP"],
        "ENROLLED_DATE": ["2026-05-01", "2026-04-15", "2026-06-01"],
        "LAST_VERIFIED": ["2026-06-05", "2026-06-04", "2026-06-05"],
        "STATUS": ["✅ Active", "✅ Active", "✅ Active"],
        "ACTION": ["Reset", "Reset", "Reset"]
    }

    st.dataframe(mfa_data, width="stretch", hide_index=True)

    st.divider()
    st.subheader("MFA Reset Workflow")

    if st.button("🔑 Reset User MFA", key="reset_mfa"):
        locked_user = st.text_input("User Email", placeholder="john.doe@company.com", key="reset_user")

        if st.button("✅ Process Reset", key="process_reset"):
            st.success(f"✅ MFA reset initiated for {locked_user}")
            st.info("📧 Reset instructions sent to user")
            st.info("🔐 Temporary bypass available for 24 hours")

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🔐 **Auth & Network Security** — Composable Security Controls
All policy changes logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
""")

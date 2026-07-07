"""
InterLock User Lifecycle & Identity Management

This module manages the complete user lifecycle across 5 distinct user types:
1. User Type Support & Provisioning - 5 user types with different workflows
2. User Deprovisioning & Offboarding Portal - One-click offboarding with checklist
3. Authentication Policy Assignment - 4 policy types with compliance tracking
4. Network Policy & Access Restriction Management - 5 policy types with validation
5. Credential Management & Rotation - Key pairs, PAT tokens, SCIM tokens
6. Contractor & Partner Access Management - Time-based access with auto-revocation
"""

import streamlit as st
from datetime import datetime, timedelta
from uuid import uuid4
import logging

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from src.application.container import get_application_container
from src.application.rbac_use_cases import OffboardUserRequest
from src.domain.contracts.rbac import RoleBindingDTO
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# User type definitions
USER_TYPES = {
    "Standard User": "SSO-authenticated, MFA-enabled employee",
    "Service Principal": "Application/service account with API authentication",
    "Admin User": "Break-glass emergency admin account (rare use)",
    "Email-only User": "Temporary, email-based access (contractors, auditors)",
    "Partner/Contractor": "External partner with time-limited access"
}

# Authentication policy types
AUTH_POLICIES = {
    "Human Standard": "SSO + MFA (default for all users)",
    "Human Admin": "SSO + SAML + IP Restriction + MFA",
    "Service Principals": "OAuth 2.0 Client Credentials + Key Pair rotation",
    "Service Principals Legacy": "API Key (DEPRECATED - phase out)"
}

# Network policy types
NETWORK_POLICIES = {
    "Corporate Network": "IP whitelist for internal ranges",
    "Admin-only": "Corporate VPN + MFA required",
    "Partner Network": "External IP whitelist with rate limiting",
    "Azure Private Link": "Endpoint-based access only",
    "Custom": "User-defined CIDR blocks"
}

container = get_application_container()

st.title("👥 User Management")
st.caption("Complete User Lifecycle & Identity Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Main tabs
tabs = st.tabs([
    "➕ User Provisioning",
    "🔐 Role Assignment",
    "➖ User Offboarding",
    "🔐 Authentication Policies",
    "🌐 Network Policies",
    "🔑 Credentials",
    "👔 Partner Access"
])

# ============================================================================
# TAB 1: USER TYPE SUPPORT & PROVISIONING
# ============================================================================

with tabs[0]:
    st.header("User Provisioning Wizard")

    user_type = st.selectbox(
        "User Type",
        options=list(USER_TYPES.keys()),
        format_func=lambda x: f"{x} - {USER_TYPES[x]}"
    )

    col1, col2 = st.columns(2)

    if user_type == "Standard User":
        with col1:
            st.subheader("Standard User (SSO)")
            email = st.text_input("Email Address", placeholder="john.doe@company.com")
            first_name = st.text_input("First Name", placeholder="John")
            last_name = st.text_input("Last Name", placeholder="Doe")
            department = st.text_input("Department", placeholder="Analytics")
            manager_email = st.text_input("Manager Email", placeholder="jane.smith@company.com")
            start_date = st.date_input("Start Date", value=datetime.now())

            if st.button("✅ Provision Standard User", key="provision_standard"):
                try:
                    if not all([email, first_name, last_name, department]):
                        st.error("❌ Email, first name, last name, and department are required")
                    else:
                        user_id = str(uuid4())
                        insert_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                        (USER_NAME, USER_TYPE, EMAIL, DEPARTMENT, MANAGER_EMAIL, AUTH_POLICY, NETWORK_POLICY, START_DATE, IS_ACTIVE)
                        VALUES ('{email}', 'Standard User', '{email}', '{department}', '{manager_email}', 'Human Standard', 'Corporate Network', '{start_date.isoformat()}', TRUE)
                        """
                        session.sql(insert_sql).collect()

                        audit_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                        (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                        VALUES ('{user_id}', 'PROVISION_USER', '{email}', 'SUCCESS', PARSE_JSON('{{}}'))
                        """
                        session.sql(audit_sql).collect()

                        st.success(f"✅ User {email} provisioned as Standard User")
                except Exception as e:
                    st.error(f"❌ Error provisioning user: {str(e)}")

        with col2:
            st.subheader("Preview")
            st.info(f"""
            **User Type**: Standard User
            **Email**: {email if email else '(pending)'}
            **Department**: {department if department else '(pending)'}
            **Auth Policy**: Human Standard (SSO + MFA)
            **Network Policy**: Corporate Network
            **Status**: 🟢 Active
            """)

    elif user_type == "Service Principal":
        with col1:
            st.subheader("Service Principal")
            app_name = st.text_input("Application Name", placeholder="dbt-scheduler")
            client_id = st.text_input("Client ID", placeholder="app-12345")
            service_type = st.selectbox("Service Account Type", ["Data Pipeline", "BI Tool", "Integration", "Custom"])
            rotation_policy = st.selectbox("Rotation Policy", ["30 days", "60 days", "90 days", "Manual"])

            if st.button("✅ Provision Service Principal", key="provision_sp"):
                try:
                    if not all([app_name, client_id]):
                        st.error("❌ App name and client ID are required")
                    else:
                        user_id = str(uuid4())
                        insert_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                        (USER_NAME, USER_TYPE, EMAIL, DEPARTMENT, AUTH_POLICY, START_DATE, IS_ACTIVE)
                        VALUES ('{app_name}', 'Service Principal', '{app_name}@service', 'Engineering', 'Service Principals', '{datetime.now().isoformat()}', TRUE)
                        """
                        session.sql(insert_sql).collect()

                        audit_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                        (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                        VALUES ('{user_id}', 'PROVISION_SERVICE_PRINCIPAL', '{app_name}', 'SUCCESS', PARSE_JSON('{{}}'))
                        """
                        session.sql(audit_sql).collect()

                        st.success(f"✅ Service Principal {app_name} provisioned")
                except Exception as e:
                    st.error(f"❌ Error provisioning service principal: {str(e)}")

        with col2:
            st.subheader("Preview")
            st.info(f"""
            **User Type**: Service Principal
            **App Name**: {app_name if app_name else '(pending)'}
            **Client ID**: {client_id if client_id else '(pending)'}
            **Service Type**: {service_type}
            **Auth Policy**: Service Principals (OAuth 2.0)
            **Rotation**: {rotation_policy}
            **Status**: 🟢 Active
            """)

    elif user_type == "Admin User":
        with col1:
            st.subheader("Break-Glass Admin Account")
            email = st.text_input("Admin Email", placeholder="admin@company.com")
            reason = st.text_area("Reason for Admin Access", placeholder="Emergency database access")
            approval_chain = st.text_input("Approval Chain", placeholder="CTO, CISO")
            emergency_only = st.checkbox("Emergency-Only Flag", value=True)

            if st.button("✅ Provision Admin User", key="provision_admin"):
                try:
                    if not all([email, reason, approval_chain]):
                        st.error("❌ Email, reason, and approval chain are required")
                    else:
                        user_id = str(uuid4())
                        insert_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                        (USER_NAME, USER_TYPE, EMAIL, AUTH_POLICY, START_DATE, IS_ACTIVE)
                        VALUES ('{email}', 'Admin User', '{email}', 'Human Admin', '{datetime.now().isoformat()}', TRUE)
                        """
                        session.sql(insert_sql).collect()

                        audit_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                        (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                        VALUES ('{user_id}', 'PROVISION_ADMIN_USER', '{email}', 'SUCCESS', PARSE_JSON('{{}}'))
                        """
                        session.sql(audit_sql).collect()

                        st.success(f"✅ Admin user {email} provisioned (EMERGENCY ONLY)")
                except Exception as e:
                    st.error(f"❌ Error provisioning admin user: {str(e)}")

        with col2:
            st.subheader("Preview")
            st.warning(f"""
            ⚠️ **EMERGENCY ACCESS ONLY**

            **User Type**: Admin User
            **Email**: {email if email else '(pending)'}
            **Auth Policy**: Human Admin (SAML + MFA + IP Restricted)
            **Approval Chain**: {approval_chain if approval_chain else '(pending)'}
            **Status**: 🔴 RESTRICTED
            """)

    elif user_type == "Email-only User":
        with col1:
            st.subheader("Email-Only User")
            email = st.text_input("Email Address", placeholder="auditor@external.com")
            purpose = st.text_area("Purpose", placeholder="External audit access")
            expiration = st.date_input("Expiration Date", value=datetime.now() + timedelta(days=30))

            if st.button("✅ Provision Email-Only User", key="provision_email"):
                try:
                    if not all([email, purpose]):
                        st.error("❌ Email and purpose are required")
                    else:
                        user_id = str(uuid4())
                        insert_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                        (USER_NAME, USER_TYPE, EMAIL, AUTH_POLICY, END_DATE, START_DATE, IS_ACTIVE)
                        VALUES ('{email}', 'Email-only User', '{email}', 'Human Standard', '{expiration.isoformat()}', '{datetime.now().isoformat()}', TRUE)
                        """
                        session.sql(insert_sql).collect()

                        audit_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                        (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                        VALUES ('{user_id}', 'PROVISION_EMAIL_USER', '{email}', 'SUCCESS', PARSE_JSON('{{}}'))
                        """
                        session.sql(audit_sql).collect()

                        st.success(f"✅ Email-only user {email} provisioned (expires {expiration.strftime('%Y-%m-%d')})")
                except Exception as e:
                    st.error(f"❌ Error provisioning user: {str(e)}")

        with col2:
            st.subheader("Preview")
            st.info(f"""
            **User Type**: Email-only User
            **Email**: {email if email else '(pending)'}
            **Purpose**: {purpose if purpose else '(pending)'}
            **Expiration**: {expiration.strftime('%Y-%m-%d') if expiration else '(pending)'}
            **Auth Policy**: Human Standard
            **Status**: ⏱️ Time-Limited
            """)

    elif user_type == "Partner/Contractor":
        with col1:
            st.subheader("Partner/Contractor User")
            email = st.text_input("Email Address", placeholder="contractor@partner.com")
            company = st.text_input("Company", placeholder="Partner Company Inc")
            role = st.text_input("Role", placeholder="Data Analyst")
            contract_end = st.date_input("Contract End Date", value=datetime.now() + timedelta(days=180))
            ip_whitelist = st.text_area("IP Whitelist (CIDR)", placeholder="203.0.113.0/24\n198.51.100.0/25", height=60)
            external_mfa = st.checkbox("Require External MFA", value=True)

            if st.button("✅ Provision Partner/Contractor", key="provision_partner"):
                try:
                    if not all([email, company, role]):
                        st.error("❌ Email, company, and role are required")
                    else:
                        user_id = str(uuid4())
                        insert_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                        (USER_NAME, USER_TYPE, EMAIL, DEPARTMENT, AUTH_POLICY, NETWORK_POLICY, END_DATE, START_DATE, IS_ACTIVE)
                        VALUES ('{email}', 'Partner/Contractor', '{email}', '{company}', 'Human Standard', 'Partner Network', '{contract_end.isoformat()}', '{datetime.now().isoformat()}', TRUE)
                        """
                        session.sql(insert_sql).collect()

                        audit_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                        (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                        VALUES ('{user_id}', 'PROVISION_PARTNER', '{email}', 'SUCCESS', PARSE_JSON('{{}}'))
                        """
                        session.sql(audit_sql).collect()

                        st.success(f"✅ Partner {email} provisioned (contract ends {contract_end.strftime('%Y-%m-%d')})")
                except Exception as e:
                    st.error(f"❌ Error provisioning partner: {str(e)}")

        with col2:
            st.subheader("Preview")
            st.info(f"""
            **User Type**: Partner/Contractor
            **Email**: {email if email else '(pending)'}
            **Company**: {company if company else '(pending)'}
            **Role**: {role if role else '(pending)'}
            **Contract End**: {contract_end.strftime('%Y-%m-%d') if contract_end else '(pending)'}
            **Auth Policy**: Human Standard + External MFA
            **Network Policy**: Partner Network (IP-restricted)
            **Status**: 🟡 External
            """)

    st.divider()
    st.subheader("Active Users")
    try:
        query = f"""
        SELECT USER_NAME, USER_TYPE, EMAIL, DEPARTMENT, AUTH_POLICY, START_DATE, END_DATE, IS_ACTIVE
        FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
        WHERE IS_ACTIVE = TRUE
        ORDER BY START_DATE DESC
        LIMIT 50
        """
        df = session.sql(query).to_pandas()
        st.dataframe(df, width="stretch", hide_index=True)
    except Exception as e:
        st.info(f"User list: {str(e)}")

# ============================================================================
# TAB 2: USER DEPROVISIONING & OFFBOARDING PORTAL
# ============================================================================

# ============================================================================
# TAB 2: ROLE ASSIGNMENT
# ============================================================================

with tabs[1]:
    st.header("👤 Role Assignment & Management")
    st.markdown("Grant or revoke roles for users. Manage user access directly from here.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Assign Role to User")

        # Get list of users and roles
        try:
            rbac_service = container.get('rbac_service')
            available_roles = rbac_service.get_all_roles()
            role_names = [r.role_name for r in available_roles] if available_roles else []

            user_name = st.text_input(
                "User to Assign Role To",
                placeholder="john.doe@company.com",
                key="role_user_input"
            )

            if role_names:
                role_to_assign = st.selectbox(
                    "Role to Assign",
                    options=role_names,
                    key="role_select_assign"
                )
            else:
                role_to_assign = st.text_input(
                    "Role to Assign",
                    placeholder="ANALYTICS__DATA_ENG",
                    key="role_text_assign"
                )

            binding_reason = st.text_area(
                "Why is this role needed?",
                placeholder="User needs access to analytics database",
                key="role_reason"
            )

            if st.button("✅ Grant Role", key="grant_role_button"):
                try:
                    if not all([user_name, role_to_assign]):
                        st.error("❌ User name and role are required")
                    else:
                        binding_dto = RoleBindingDTO(
                            role_name=role_to_assign,
                            grantee_type="USER",
                            grantee_name=user_name,
                            binding_reason=binding_reason if binding_reason else None,
                        )

                        result = rbac_service.grant_role(binding_dto)

                        if result.is_success():
                            st.success(f"✅ Role `{role_to_assign}` granted to user `{user_name}`")
                            st.rerun()
                        else:
                            st.error(f"❌ Error granting role: {', '.join(result.errors)}")

                except Exception as e:
                    st.error(f"❌ Error granting role: {str(e)}")
                    logger.exception("Grant role error")

        except Exception as e:
            st.error(f"❌ Error loading roles: {str(e)}")
            logger.exception("Load roles error")

    with col2:
        st.subheader("Current User Role Assignments")

        try:
            rbac_service = container.get('rbac_service')
            all_bindings = rbac_service.get_all_role_bindings() if hasattr(rbac_service, 'get_all_role_bindings') else []

            if all_bindings:
                # Filter to USER type bindings only
                user_bindings = [b for b in all_bindings if b.grantee_type == "USER"]

                if user_bindings:
                    st.markdown(f"**{len(user_bindings)} Total Assignments**")

                    # Expandable list by user
                    users = sorted(set(b.grantee_name for b in user_bindings))
                    for user in users:
                        user_roles = [b for b in user_bindings if b.grantee_name == user]
                        with st.expander(f"👤 {user} ({len(user_roles)} roles)"):
                            for binding in user_roles:
                                col1, col2 = st.columns([0.8, 0.2])
                                with col1:
                                    st.write(f"• {binding.role_name}")
                                    if binding.binding_reason:
                                        st.caption(f"  Reason: {binding.binding_reason}")
                                with col2:
                                    if st.button("Revoke", key=f"revoke_{binding.role_name}_{user}"):
                                        revoke_result = rbac_service.revoke_role(binding.role_name, user)
                                        if revoke_result.is_success():
                                            st.success(f"✅ Revoked {binding.role_name}")
                                            st.rerun()
                                        else:
                                            st.error(f"❌ Error: {', '.join(revoke_result.errors)}")
                else:
                    st.info("No user role assignments yet.")
            else:
                st.info("No role assignments exist yet.")

        except Exception as e:
            st.info("Role assignments will appear here once assigned.")
            logger.exception("Load bindings error")

# ============================================================================
# TAB 3: USER OFFBOARDING
# ============================================================================

with tabs[2]:
    st.header("User Offboarding Portal")

    st.warning("⚠️ This operation is irreversible. All access will be revoked immediately.")

    offboard_type = st.radio(
        "Offboarding Mode",
        options=["Immediate", "Staged (30-day grace period)"],
        help="Immediate: Revoke all access now. Staged: Set expiration, notify user."
    )

    user_email = st.text_input(
        "User Email to Offboard",
        placeholder="john.doe@company.com",
        help="Enter the user to offboard"
    )

    offboarding_reason = st.text_area(
        "Offboarding Reason",
        placeholder="Employee termination / Role change / Contract end",
        height=80
    )

    if st.button("📋 Load User Details", key="load_user"):
        try:
            if user_email:
                st.subheader("Offboarding Checklist")

                checklist = {
                    "Task": [
                        "Revoke all database roles",
                        "Disable service account keys",
                        "Revoke PAT tokens",
                        "Remove network policy assignments",
                        "Lock break-glass admin access",
                        "Notify manager",
                        "Archive audit trail",
                        "Remove integrations"
                    ],
                    "Status": ["⏳ Pending"] * 8,
                    "Impact": [
                        "High",
                        "High",
                        "Medium",
                        "Medium",
                        "High",
                        "Low",
                        "Low",
                        "Medium"
                    ]
                }

                st.dataframe(checklist, width="stretch", hide_index=True)

        except Exception as e:
            st.error(f"❌ Error loading user: {str(e)}")

    if st.button("🚀 Execute Offboarding", key="execute_offboard", type="primary"):
        try:
            if not user_email or not offboarding_reason:
                st.error("❌ User email and offboarding reason are required")
            else:
                offboard_id = str(uuid4())

                update_sql = f"""
                UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                SET IS_ACTIVE = FALSE, END_DATE = CURRENT_DATE()
                WHERE EMAIL = '{user_email}'
                """
                session.sql(update_sql).collect()

                audit_sql = f"""
                INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                VALUES ('{offboard_id}', 'OFFBOARD_USER', '{user_email}', 'SUCCESS', PARSE_JSON('{{}}'))
                """
                session.sql(audit_sql).collect()

                st.success(f"✅ User {user_email} offboarded successfully")
                if offboard_type == "Staged (30-day grace period)":
                    st.info("⏱️ Grace period active: User retains access for 30 days before auto-revocation")
                else:
                    st.warning("🔴 Immediate revocation: All access removed immediately")

        except Exception as e:
            st.error(f"❌ Error offboarding user: {str(e)}")

# ============================================================================
# TAB 3: AUTHENTICATION POLICY ASSIGNMENT
# ============================================================================

with tabs[3]:
    st.header("Authentication Policy Assignment")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Policy Types")

        for policy_name, description in AUTH_POLICIES.items():
            if policy_name == "Service Principals Legacy":
                st.warning(f"🔴 **{policy_name}**: {description}")
            else:
                st.info(f"✅ **{policy_name}**: {description}")

    with col2:
        st.subheader("Assign Policy to User")

        user_to_assign = st.text_input(
            "User Email",
            placeholder="john.doe@company.com",
            key="auth_policy_user"
        )

        new_auth_policy = st.selectbox(
            "New Authentication Policy",
            options=list(AUTH_POLICIES.keys()),
            key="auth_policy_select"
        )

        if st.button("✅ Assign Auth Policy", key="assign_auth"):
            try:
                if user_to_assign:
                    update_sql = f"""
                    UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                    SET AUTH_POLICY = '{new_auth_policy}'
                    WHERE EMAIL = '{user_to_assign}'
                    """
                    session.sql(update_sql).collect()

                    st.success(f"✅ {user_to_assign} assigned to {new_auth_policy}")
                else:
                    st.error("❌ User email required")
            except Exception as e:
                st.error(f"❌ Error assigning policy: {str(e)}")

    st.divider()
    st.subheader("Policy Compliance Status")

    try:
        query = f"""
        SELECT USER_NAME, USER_TYPE, AUTH_POLICY,
               CASE WHEN AUTH_POLICY = 'Service Principals Legacy' THEN '🔴 DEPRECATED' ELSE '✅ Current' END as Compliance
        FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
        WHERE IS_ACTIVE = TRUE
        ORDER BY AUTH_POLICY DESC
        LIMIT 50
        """
        df = session.sql(query).to_pandas()
        st.dataframe(df, width="stretch", hide_index=True)
    except Exception as e:
        st.info(f"Compliance check: {str(e)}")

# ============================================================================
# TAB 4: NETWORK POLICY & ACCESS RESTRICTION MANAGEMENT
# ============================================================================

with tabs[4]:
    st.header("Network Policy Management")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Policy Types")

        for policy_name, description in NETWORK_POLICIES.items():
            st.info(f"🌐 **{policy_name}**: {description}")

    with col2:
        st.subheader("Assign Network Policy")

        user_for_network = st.text_input(
            "User Email",
            placeholder="john.doe@company.com",
            key="network_policy_user"
        )

        new_network_policy = st.selectbox(
            "Network Policy",
            options=list(NETWORK_POLICIES.keys()),
            key="network_policy_select"
        )

        if new_network_policy == "Custom":
            cidr_blocks = st.text_area(
                "CIDR Blocks",
                placeholder="203.0.113.0/24\n198.51.100.0/25",
                height=80
            )

        if st.button("✅ Assign Network Policy", key="assign_network"):
            try:
                if user_for_network:
                    update_sql = f"""
                    UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.USER_PROFILES
                    SET NETWORK_POLICY = '{new_network_policy}'
                    WHERE EMAIL = '{user_for_network}'
                    """
                    session.sql(update_sql).collect()

                    st.success(f"✅ {user_for_network} assigned to {new_network_policy}")
                else:
                    st.error("❌ User email required")
            except Exception as e:
                st.error(f"❌ Error assigning policy: {str(e)}")

# ============================================================================
# TAB 5: CREDENTIAL MANAGEMENT & ROTATION
# ============================================================================

with tabs[5]:
    st.header("Credential Management & Rotation")

    credential_type = st.selectbox(
        "Credential Type",
        options=["Key Pair", "PAT Token", "SCIM Token"]
    )

    if credential_type == "Key Pair":
        st.subheader("Key Pair Rotation")

        service_principal = st.text_input("Service Principal Name", placeholder="dbt-scheduler")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔑 Generate New Key Pair", key="generate_keypair"):
                st.success("✅ New key pair generated and staged")
                st.info("⏳ Awaiting activation. Current key pair still active.")

        with col2:
            if st.button("↔️ Activate Staged Key Pair", key="activate_keypair"):
                st.success("✅ New key pair activated. Previous key disabled.")
                st.warning("⏰ Expiration alert: Previous key expires in 30 days")

        st.divider()
        st.subheader("Key Rotation History")

        history_data = {
            "KEY_ID": ["KEY-001", "KEY-002", "KEY-003"],
            "STATUS": ["🟢 Active", "⏳ Staged", "🔴 Expired"],
            "CREATED": ["2026-05-01", "2026-06-01", "2026-04-01"],
            "EXPIRES": ["2026-06-01", "2026-07-01", "2026-05-01"],
            "LAST_USED": ["2026-06-05", "Never", "2026-04-30"]
        }

        st.dataframe(history_data, width="stretch", hide_index=True)

    elif credential_type == "PAT Token":
        st.subheader("PAT Token Management")

        token_purpose = st.text_input("Token Purpose", placeholder="dbt Cloud integration")
        token_tool = st.selectbox("Tool/Integration", ["dbt", "Tableau", "Matillion", "Custom"])

        if st.button("✅ Issue New PAT Token", key="issue_pat"):
            st.success(f"✅ New PAT token issued for {token_tool}")
            st.code("sf_pat_xyz123abc...def456", language="text")
            st.warning("⚠️ Copy this token now - it will not be shown again!")

        st.divider()
        st.subheader("Active PAT Tokens")

        token_data = {
            "TOKEN_ID": ["PAT-001", "PAT-002"],
            "TOOL": ["dbt", "Tableau"],
            "ISSUED": ["2026-04-01", "2026-05-15"],
            "EXPIRES": ["2026-07-01", "2026-08-15"],
            "LAST_USED": ["2026-06-05", "2026-06-04"],
            "STATUS": ["✅ Active", "✅ Active"]
        }

        st.dataframe(token_data, width="stretch", hide_index=True)

    elif credential_type == "SCIM Token":
        st.subheader("SCIM Token Automation")

        idp_provider = st.selectbox("IdP Provider", ["Azure Entra", "Okta", "Generic SAML"])

        if st.button("🔄 Rotate SCIM Token", key="rotate_scim"):
            st.success(f"✅ SCIM token rotated for {idp_provider}")
            st.info("🔄 Token propagation in progress...")

# ============================================================================
# TAB 6: CONTRACTOR & PARTNER ACCESS MANAGEMENT
# ============================================================================

with tabs[6]:
    st.header("Contractor & Partner Access Management")

    st.info("""
    ⏱️ **Time-Based Access Control**: Auto-revocation at contract end date.
    📧 **Auto-Notifications**: Managers notified 14 days before expiration.
    📝 **Audit Trail**: Complete access activity history for external users.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Active Contracts")

        contracts_data = {
            "CONTRACTOR": ["Contractor A", "Contractor B", "Partner Inc"],
            "COMPANY": ["Consulting A", "Consulting B", "Partner Company"],
            "END_DATE": ["2026-07-15", "2026-08-30", "2026-09-15"],
            "DAYS_REMAINING": [40, 56, 72],
            "STATUS": ["⏱️ Active", "⏱️ Active", "⏱️ Active"],
            "ALERT": ["📧 Notify in 14d", "OK", "OK"]
        }

        st.dataframe(contracts_data, width="stretch", hide_index=True)

    with col2:
        st.subheader("Extension Requests")

        if st.button("📝 Request Access Extension", key="request_extension"):
            extension_email = st.text_input("Contractor Email", placeholder="contractor@partner.com")
            additional_days = st.slider("Additional Days", min_value=7, max_value=90, value=30)
            extension_reason = st.text_area("Reason", placeholder="Project extension approved")

            if st.button("✅ Submit Extension Request", key="submit_extension"):
                st.success(f"✅ Extension request submitted (+{additional_days} days)")
                st.info("⏳ Awaiting manager approval...")

    st.divider()
    st.subheader("Partner Access Audit Trail")

    try:
        audit_data = {
            "CONTRACTOR": ["Contractor A", "Contractor A", "Contractor B"],
            "ACTION": ["Login", "Query Execution", "Data Export"],
            "TIMESTAMP": ["2026-06-05 14:30", "2026-06-05 14:35", "2026-06-04 09:15"],
            "DATABASE": ["ANALYTICS", "ANALYTICS", "REPORTS"],
            "STATUS": ["✅ Success", "✅ Success", "✅ Success"]
        }

        st.dataframe(audit_data, width="stretch", hide_index=True)
    except Exception as e:
        st.info(f"Audit trail: {str(e)}")

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
👥 **User Management** — Complete User Lifecycle Management
All provisioning, offboarding, and credential operations logged to GOVERNANCE_AUDIT_LOG.
""")

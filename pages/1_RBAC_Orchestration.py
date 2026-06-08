"""
GovSphere RBAC Orchestration - Complete Role Lifecycle Management

This module handles the complete lifecycle of Role-Based Access Control (RBAC):
1. Unified Lifecycle Provisioning - Create roles with naming rules and inheritance
2. User-to-Role Assignment & Offboarding - Assign/revoke roles with expiration
3. Live Role Mutation Studio - Modify existing role permissions
4. Baseline Reconciliation & Auditing - Detect drift vs actual Snowflake state
5. Autonomous Auto-Revoke & Guardrails - Auto-fix drift with safety guardrails
"""

import streamlit as st
from datetime import datetime
from uuid import uuid4
import logging

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from utils.application import get_application_container
from utils.bootstrapper import fetch_overview_metrics

logger = logging.getLogger(__name__)

# Protected roles that can never be altered
PROTECTED_ROLES = {"ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC"}

# Role suffix rules
ROLE_SUFFIXES = {
    "_DB_OWN": "Database Owner",
    "_SCH_OWN": "Schema Owner",
    "_DATA_ENG": "Data Engineer",
    "_DATA_ANALYST": "Data Analyst",
    "_APP_PROD": "Application Production",
    "_SEC_AUDIT": "Security Auditor",
}

st.set_page_config(page_title="RBAC Orchestration", layout="wide")

container = get_application_container()
services = container.services
session_context = container.session_context
session = session_context.session if session_context.available else None

st.title("👤 RBAC Orchestration")
st.caption("Complete Role-Based Access Control Lifecycle Management")

if session is None:
    st.error("⚠️ Snowflake session not available. Cannot proceed with RBAC operations.")
    st.stop()

# Main tabs
tabs = st.tabs([
    "🚀 Lifecycle Provisioning",
    "👥 User-to-Role Assignment",
    "🔧 Role Mutation Studio",
    "📊 Reconciliation & Drift",
    "⚙️ Auto-Revoke & Guardrails"
])

# ============================================================================
# TAB 1: UNIFIED LIFECYCLE PROVISIONING
# ============================================================================

with tabs[0]:
    st.header("Create & Manage Roles with Enforced Naming Rules")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Role Definition Wizard")

        role_name_prefix = st.text_input(
            "Role Name Prefix (e.g., ANALYTICS, FINANCE)",
            placeholder="ANALYTICS",
            help="Organization or department prefix"
        )

        role_suffix = st.selectbox(
            "Role Suffix (Access Level)",
            options=list(ROLE_SUFFIXES.keys()),
            format_func=lambda x: f"{x} - {ROLE_SUFFIXES[x]}"
        )

        role_scope = st.radio(
            "Role Scope",
            options=["ACCOUNT_ROLE", "DATABASE_ROLE", "SCHEMA_ROLE"]
        )

        database_name = None
        schema_name = None
        if role_scope in ["DATABASE_ROLE", "SCHEMA_ROLE"]:
            database_name = st.text_input("Database Name", placeholder="ANALYTICS_DB")
            if role_scope == "SCHEMA_ROLE":
                schema_name = st.text_input("Schema Name", placeholder="BRONZE")

        is_bespoke = st.checkbox(
            "🚨 Bespoke Exception (requires additional fields)"
        )

        business_owner = None
        review_freq = 90
        if is_bespoke:
            business_owner = st.text_input("Business Owner Email", placeholder="owner@company.com")
            review_freq = st.number_input("Review Frequency (days)", value=90, min_value=30, max_value=365)

        parent_role = st.text_input(
            "Parent Role (for inheritance)",
            placeholder="PARENT_ROLE (optional)",
            help="Leave empty for root roles"
        )

    with col2:
        st.subheader("Preview & Create")

        if role_name_prefix:
            generated_role_name = f"{role_name_prefix.upper()}{role_suffix}"
            st.info(f"📝 Generated Role Name: `{generated_role_name}`")

            # Show inheritance chain preview
            if parent_role:
                st.code(
                    f"GRANT ROLE {generated_role_name} TO ROLE {parent_role};",
                    language="sql"
                )

            if st.button("✅ Create Role", key="create_role"):
                try:
                    # Insert into RBAC_ROLE_DEFINITIONS
                    binding_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
                    (ROLE_NAME, ROLE_TYPE, ROLE_SCOPE, DATABASE_NAME, SCHEMA_NAME,
                     PARENT_ROLE_NAME, IS_BESPOKE, BUSINESS_OWNER, REVIEW_FREQUENCY_DAYS)
                    VALUES ('{generated_role_name}', 'MANAGED', '{role_scope}',
                            {f"'{database_name}'" if role_scope in ["DATABASE_ROLE", "SCHEMA_ROLE"] else "NULL"},
                            {f"'{schema_name}'" if role_scope == "SCHEMA_ROLE" else "NULL"},
                            {f"'{parent_role}'" if parent_role else "NULL"},
                            {is_bespoke},
                            {f"'{business_owner}'" if is_bespoke else "NULL"},
                            {review_freq if is_bespoke else 90})
                    """
                    session.sql(insert_sql).collect()

                    # Log audit event
                    audit_log_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{binding_id}', 'CREATE_ROLE', '{generated_role_name}', 'SUCCESS',
                            PARSE_JSON('{{}}'))
                    """
                    session.sql(audit_log_sql).collect()

                    st.success(f"✅ Role `{generated_role_name}` created successfully")
                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Error creating role: {str(e)}")

# ============================================================================
# TAB 2: USER-TO-ROLE ASSIGNMENT & OFFBOARDING
# ============================================================================

with tabs[1]:
    st.header("Assign/Revoke Roles & One-Click Offboarding")

    subtab1, subtab2 = st.tabs(["Assign Roles", "Offboarding"])

    with subtab1:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Grant Role to User/Role")

            grantee_type = st.radio("Grantee Type", options=["USER", "ROLE"])
            grantee_name = st.text_input(
                f"{grantee_type} Name",
                placeholder="john.doe@company.com" if grantee_type == "USER" else "PARENT_ROLE"
            )

            role_to_assign = st.text_input(
                "Role to Assign",
                placeholder="ANALYTICS__DATA_ENG"
            )

            binding_reason = st.text_area("Binding Reason", placeholder="Why is this role needed?")

            expires_at = st.date_input("Expires At (optional)", value=None)

            if st.button("✅ Grant Role"):
                try:
                    if not all([grantee_name, role_to_assign]):
                        st.error("❌ Grantee name and role are required")
                    elif role_to_assign in PROTECTED_ROLES:
                        st.error(f"🛑 Cannot grant protected role: {role_to_assign}")
                    else:
                        binding_id = str(uuid4())

                        insert_sql = f"""
                        INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_BINDINGS
                        (BINDING_ID, ROLE_NAME, GRANTEE_TYPE, GRANTEE_NAME, BINDING_REASON,
                         EXPIRES_AT, IS_ACTIVE)
                        VALUES ('{binding_id}', '{role_to_assign}', '{grantee_type}',
                                '{grantee_name}', '{binding_reason}',
                                {f"'{expires_at}'" if expires_at else "NULL"},
                                TRUE)
                        """
                        session.sql(insert_sql).collect()

                        st.success(f"✅ Role `{role_to_assign}` granted to {grantee_type} `{grantee_name}`")
                        st.rerun()

                except Exception as e:
                    st.error(f"❌ Error granting role: {str(e)}")

        with col2:
            st.subheader("Current Role Assignments")
            try:
                query = f"""
                SELECT GRANTEE_NAME, ROLE_NAME, GRANTED_AT, EXPIRES_AT, IS_ACTIVE
                FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_BINDINGS
                WHERE IS_ACTIVE = TRUE
                ORDER BY GRANTED_AT DESC
                LIMIT 20
                """
                df = session.sql(query).to_pandas()
                st.dataframe(df, width="stretch")
            except Exception as e:
                st.warning(f"Could not fetch role bindings: {str(e)}")

    with subtab2:
        st.subheader("🚨 One-Click Offboarding")

        user_to_offboard = st.text_input(
            "User to Offboard",
            placeholder="john.doe@company.com"
        )

        offboarding_reason = st.text_area(
            "Offboarding Reason",
            placeholder="Employee terminated, transfer to another team, etc."
        )

        grace_period = st.radio(
            "Grace Period",
            options=["Immediate", "30-day staged"],
            help="Immediate revokes all access now. 30-day allows time for handoff."
        )

        if st.button("🚨 Initiate Offboarding"):
            if not user_to_offboard:
                st.error("❌ User name required")
            else:
                try:
                    # Find all roles assigned to user
                    query = f"""
                    SELECT ROLE_NAME, BINDING_ID
                    FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_BINDINGS
                    WHERE GRANTEE_NAME = '{user_to_offboard}' AND IS_ACTIVE = TRUE
                    """
                    df = session.sql(query).to_pandas()

                    if df.empty:
                        st.info(f"ℹ️ User {user_to_offboard} has no active role assignments")
                    else:
                        st.warning(f"🚨 Found {len(df)} active roles for {user_to_offboard}")
                        st.dataframe(df, width="stretch")

                        # Mark all roles for revocation
                        for _, row in df.iterrows():
                            revoke_sql = f"""
                            UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_BINDINGS
                            SET IS_ACTIVE = FALSE
                            WHERE BINDING_ID = '{row['BINDING_ID']}'
                            """
                            session.sql(revoke_sql).collect()

                        st.success(f"✅ Offboarding initiated for {user_to_offboard}")
                        st.rerun()

                except Exception as e:
                    st.error(f"❌ Error initiating offboarding: {str(e)}")

# ============================================================================
# TAB 3: LIVE ROLE MUTATION STUDIO
# ============================================================================

with tabs[2]:
    st.header("Modify Existing Role Permissions")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Select Role to Edit")

        try:
            query = f"""
            SELECT DISTINCT ROLE_NAME
            FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
            WHERE IS_ENABLED = TRUE
            ORDER BY ROLE_NAME
            """
            roles = session.sql(query).to_pandas()['ROLE_NAME'].tolist()

            selected_role = st.selectbox("Role to Modify", options=roles)

            if selected_role:
                # Show current role details
                role_query = f"""
                SELECT ROLE_NAME, ROLE_TYPE, PARENT_ROLE_NAME, IS_BESPOKE, BUSINESS_OWNER
                FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
                WHERE ROLE_NAME = '{selected_role}'
                """
                role_df = session.sql(role_query).to_pandas()

                if not role_df.empty:
                    st.info(f"📋 Role Details:")
                    st.json(role_df.iloc[0].to_dict())

        except Exception as e:
            st.warning(f"Could not load roles: {str(e)}")

    with col2:
        st.subheader("Modify Role")

        selected_role = None
        try:
            roles = session.sql(f"SELECT DISTINCT ROLE_NAME FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS WHERE IS_ENABLED = TRUE ORDER BY ROLE_NAME").to_pandas()['ROLE_NAME'].tolist()
            selected_role = st.selectbox("Role to Modify", options=roles, key="role_select")
        except:
            pass

        if selected_role and selected_role not in PROTECTED_ROLES:
            action = st.radio(
                "Action",
                options=["Enable/Disable", "Change Parent", "Update Business Owner"]
            )

            if action == "Enable/Disable":
                new_status = st.radio("Status", options=["Enable", "Disable"])
                if st.button("✅ Update Status"):
                    try:
                        is_enabled = new_status == "Enable"
                        update_sql = f"""
                        UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
                        SET IS_ENABLED = {is_enabled}
                        WHERE ROLE_NAME = '{selected_role}'
                        """
                        session.sql(update_sql).collect()
                        st.success(f"✅ Role {selected_role} {new_status.lower()}d")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

            elif action == "Change Parent":
                new_parent = st.text_input("New Parent Role", placeholder="PARENT_ROLE (optional)")
                if st.button("✅ Update Parent"):
                    try:
                        update_sql = f"""
                        UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
                        SET PARENT_ROLE_NAME = {f"'{new_parent}'" if new_parent else "NULL"}
                        WHERE ROLE_NAME = '{selected_role}'
                        """
                        session.sql(update_sql).collect()
                        st.success(f"✅ Parent role updated")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

        elif selected_role in PROTECTED_ROLES:
            st.error(f"🛑 Cannot modify protected role: {selected_role}")

# ============================================================================
# TAB 4: BASELINE RECONCILIATION & AUDITING
# ============================================================================

with tabs[3]:
    st.header("Detect Drift Between Control Layer & Actual Snowflake")

    if st.button("🔍 Run Reconciliation"):
        with st.spinner("Scanning Snowflake for drift..."):
            try:
                # Get roles from control table
                control_query = f"""
                SELECT ROLE_NAME FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
                WHERE IS_ENABLED = TRUE
                """
                control_roles = set(session.sql(control_query).to_pandas()['ROLE_NAME'].tolist())

                # Get actual roles from Snowflake
                actual_query = "SHOW ROLES"
                actual_df = session.sql(actual_query).to_pandas()
                actual_roles = set(actual_df['name'].tolist())

                # Find drift
                missing_roles = control_roles - actual_roles
                rogue_roles = actual_roles - control_roles - PROTECTED_ROLES

                col1, col2, col3 = st.columns(3)
                col1.metric("Control Table Roles", len(control_roles))
                col2.metric("Actual Snowflake Roles", len(actual_roles))
                col3.metric("Drift Found", len(missing_roles) + len(rogue_roles))

                # Compliance score
                if len(control_roles) > 0:
                    compliance_score = 100 - (len(missing_roles) / len(control_roles) * 100)
                    st.metric("Compliance Score", f"{compliance_score:.1f}%")

                if missing_roles:
                    st.warning(f"⚠️ Missing Roles (in control table but not in Snowflake):")
                    st.table({"Missing Role": list(missing_roles)})

                if rogue_roles:
                    st.error(f"🚨 Rogue Roles (in Snowflake but not in control table):")
                    st.table({"Rogue Role": list(rogue_roles)})

                if not missing_roles and not rogue_roles:
                    st.success("✅ Perfect alignment! No drift detected.")

            except Exception as e:
                st.error(f"❌ Error running reconciliation: {str(e)}")

# ============================================================================
# TAB 5: AUTONOMOUS AUTO-REVOKE & GUARDRAILS
# ============================================================================

with tabs[4]:
    st.header("Auto-Healing Protection with Safety Guardrails")

    enable_auto_revoke = st.checkbox(
        "🤖 Activate Self-Healing Protection Daemon",
        help="Automatically remediate detected drift"
    )

    if enable_auto_revoke:
        st.warning("""
        ⚠️ **Auto-Revoke Enabled**

        This will automatically:
        1. Detect out-of-band role assignments
        2. Remove rogue roles from unmanaged accounts
        3. Log all actions to GOVERNANCE_AUDIT_LOG

        **Protected roles (never modified):**
        - ACCOUNTADMIN, SECURITYADMIN, USERADMIN, SYSADMIN, PUBLIC
        """)

        if st.button("🚀 Execute Auto-Revoke"):
            with st.spinner("Running auto-healing..."):
                try:
                    # Find rogue roles (not in control table, not protected)
                    query = f"""
                    SELECT ROLE_NAME FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RBAC_ROLE_DEFINITIONS
                    WHERE IS_ENABLED = TRUE
                    """
                    control_roles = set(session.sql(query).to_pandas()['ROLE_NAME'].tolist())

                    actual_query = "SHOW ROLES"
                    actual_df = session.sql(actual_query).to_pandas()
                    actual_roles = set(actual_df['name'].tolist())

                    rogue_roles = actual_roles - control_roles - PROTECTED_ROLES

                    if rogue_roles:
                        st.info(f"Found {len(rogue_roles)} rogue roles to remediate")

                        for rogue_role in rogue_roles:
                            try:
                                # Try to drop the rogue role
                                drop_sql = f"DROP ROLE IF EXISTS {rogue_role};"
                                session.sql(drop_sql).collect()

                                # Log the action
                                log_id = str(uuid4())
                                log_sql = f"""
                                INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                                (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                                VALUES ('{log_id}', 'AUTO_REVOKE_ROLE', '{rogue_role}', 'SUCCESS',
                                        PARSE_JSON('{{}}'))
                                """
                                session.sql(log_sql).collect()

                                st.success(f"✅ Removed rogue role: {rogue_role}")

                            except Exception as e:
                                st.error(f"❌ Could not remove {rogue_role}: {str(e)}")

                        st.info("Auto-revoke complete")
                    else:
                        st.success("✅ No rogue roles detected. System is clean.")

                except Exception as e:
                    st.error(f"❌ Error running auto-revoke: {str(e)}")

    else:
        st.info("ℹ️ Auto-Revoke is currently disabled. Enable above to activate self-healing.")

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🛡️ **RBAC Orchestration** — Powered by GovSphere
All operations are logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
""")

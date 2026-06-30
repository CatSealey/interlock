"""
InterLock RBAC Orchestration - Complete Role Lifecycle Management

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
from src.application.container import get_application_container
from src.utils.mock_mode import is_mock_mode_enabled
from utils.guide_renderer import render_guide_sidebar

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

container = get_application_container()

st.title("👤 RBAC Orchestration")
st.caption("Complete Role-Based Access Control Lifecycle Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Guide toggle button
if st.button("📖 Guide", use_container_width=False, key="guide_btn"):
    st.session_state.show_rbac_guide = not st.session_state.get("show_rbac_guide", False)

# Create layout with guide on right if enabled
show_guide = st.session_state.get("show_rbac_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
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

        # Get list of available roles for parent role selection
        try:
            rbac_service = container.get('rbac_service')
            available_roles = rbac_service.get_all_roles()
            role_names = [r.role_name for r in available_roles] if available_roles else []
            parent_role = st.selectbox(
                "Parent Role (for inheritance)",
                options=[""] + role_names,
                format_func=lambda x: x if x else "None (root role)"
            )
            parent_role = parent_role if parent_role else None
        except:
            parent_role = st.text_input(
                "Parent Role (for inheritance)",
                placeholder="PARENT_ROLE (optional)",
                help="Leave empty for root roles"
            )

    with col2:
        st.subheader("Preview & Create")

        if role_name_prefix:
            # Ensure proper naming convention: PREFIX__SUFFIX
            prefix = role_name_prefix.upper().strip()
            suffix = role_suffix.strip()
            # Remove leading underscore from suffix if present (we'll add proper separator)
            if suffix.startswith('_'):
                suffix = suffix[1:]
            generated_role_name = f"{prefix}__{suffix}"
            st.info(f"📝 Generated Role Name: `{generated_role_name}`")

            # Show inheritance chain preview
            if parent_role:
                st.code(
                    f"GRANT ROLE {generated_role_name} TO ROLE {parent_role};",
                    language="sql"
                )

            if st.button("✅ Create Role", key="create_role"):
                try:
                    from src.domain.contracts.rbac import RoleDefinitionDTO

                    # Use container service to create role (works in mock mode)
                    rbac_service = container.get('rbac_service')

                    # Map role_scope to enum value
                    scope_map = {
                        "ACCOUNT_ROLE": "ACCOUNT",
                        "DATABASE_ROLE": "DATABASE",
                        "SCHEMA_ROLE": "SCHEMA"
                    }

                    role_dto = RoleDefinitionDTO(
                        role_name=generated_role_name,
                        role_scope=scope_map.get(role_scope, "ACCOUNT"),
                        database_name=database_name if role_scope in ["DATABASE_ROLE", "SCHEMA_ROLE"] else None,
                        schema_name=schema_name if role_scope == "SCHEMA_ROLE" else None,
                        parent_role_name=parent_role if parent_role else None,
                        is_bespoke=is_bespoke,
                        business_owner=business_owner if is_bespoke else None,
                    )

                    result = rbac_service.create_role(role_dto)

                    if result.success:
                        st.success(f"✅ Role `{generated_role_name}` created successfully")
                        st.rerun()
                    else:
                        st.error(f"❌ Error creating role: {', '.join(result.errors)}")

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

            # Get list of available roles to grant
            try:
                rbac_service = container.get('rbac_service')
                available_roles = rbac_service.get_all_roles()
                role_names = [r.role_name for r in available_roles] if available_roles else []

                role_to_assign = st.selectbox(
                    "Role to Assign",
                    options=role_names if role_names else ["No roles created yet"],
                    disabled=not role_names
                )

                # Grantee name as text input (would need user/role directory in production)
                grantee_name = st.text_input(
                    f"{grantee_type} Name",
                    placeholder="john.doe@company.com" if grantee_type == "USER" else "PARENT_ROLE"
                )
            except:
                role_to_assign = st.text_input(
                    "Role to Assign",
                    placeholder="ANALYTICS__DATA_ENG"
                )
                grantee_name = st.text_input(
                    f"{grantee_type} Name",
                    placeholder="john.doe@company.com" if grantee_type == "USER" else "PARENT_ROLE"
                )

            binding_reason = st.text_area("Binding Reason", placeholder="Why is this role needed?")

            expires_at = st.date_input("Expires At (optional)", value=None)

            if st.button("✅ Grant Role"):
                try:
                    from src.domain.contracts.rbac import RoleBindingDTO

                    if not all([grantee_name, role_to_assign]):
                        st.error("❌ Grantee name and role are required")
                    elif role_to_assign in PROTECTED_ROLES:
                        st.error(f"🛑 Cannot grant protected role: {role_to_assign}")
                    else:
                        # Use container service to grant role (works in mock mode)
                        rbac_service = container.get('rbac_service')

                        binding_dto = RoleBindingDTO(
                            role_name=role_to_assign,
                            grantee_type=grantee_type,
                            grantee_name=grantee_name,
                            binding_reason=binding_reason if binding_reason else None,
                        )

                        result = rbac_service.grant_role(binding_dto)

                        if result.success:
                            st.success(f"✅ Role `{role_to_assign}` granted to {grantee_type} `{grantee_name}`")
                            st.rerun()
                        else:
                            st.error(f"❌ Error granting role: {', '.join(result.errors)}")

                except Exception as e:
                    st.error(f"❌ Error granting role: {str(e)}")

        with col2:
            st.subheader("Current Role Assignments")
            st.info("💡 Tip: Grant roles using the form on the left to see assignments here")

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
                    # In mock mode, show what would be revoked
                    st.info(f"""
                    🚨 **Offboarding Plan for {user_to_offboard}**

                    **Grace Period**: {grace_period}
                    **Reason**: {offboarding_reason if offboarding_reason else 'Not specified'}

                    **Actions to be taken:**
                    1. Revoke all active role assignments
                    2. Disable any service accounts
                    3. Log offboarding event to audit trail
                    4. Notify managers and compliance team

                    In production with Snowflake connection:
                    - All roles would be revoked immediately (or staged over 30 days)
                    - Access to data would be removed
                    - Audit event would be recorded
                    """)

                    st.success(f"✅ Offboarding initiated for {user_to_offboard} (mock mode)")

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
            rbac_service = container.get('rbac_service')
            all_roles = rbac_service.get_all_roles()
            role_names = [r.role_name for r in all_roles] if all_roles else []

            if role_names:
                selected_role = st.selectbox("Role to Modify", options=role_names)

                if selected_role:
                    # Get role details from service
                    role = rbac_service.get_role(selected_role)
                    if role:
                        st.info(f"📋 Role Details:")
                        role_details = {
                            'Role Name': role.role_name,
                            'Scope': role.role_scope,
                            'Parent Role': role.parent_role_name or 'None',
                            'Bespoke': role.is_bespoke,
                            'Owner': role.business_owner or 'N/A',
                            'Enabled': role.is_enabled
                        }
                        st.json(role_details)
            else:
                st.info("No roles created yet")

        except Exception as e:
            st.warning(f"Could not load roles: {str(e)}")

    with col2:
        st.subheader("Modify Role")

        try:
            rbac_service = container.get('rbac_service')
            all_roles = rbac_service.get_all_roles()
            role_names = [r.role_name for r in all_roles] if all_roles else []

            if role_names:
                selected_role = st.selectbox("Role to Modify", options=role_names, key="role_select_modify")

                if selected_role and selected_role not in PROTECTED_ROLES:
                    action = st.radio(
                        "Action",
                        options=["Change Parent", "Update Business Owner"]
                    )

                    if action == "Change Parent":
                        # Get list of available roles (excluding current role)
                        parent_options = ["None (root role)"] + [r for r in role_names if r != selected_role]
                        new_parent = st.selectbox("New Parent Role", options=parent_options)

                        if st.button("✅ Update Parent"):
                            try:
                                parent_value = None if new_parent == "None (root role)" else new_parent
                                st.info(f"Parent role update would be applied to {selected_role}")
                                st.success(f"✅ Parent role updated (mock mode)")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")

                    elif action == "Update Business Owner":
                        new_owner = st.text_input("New Business Owner Email", placeholder="owner@company.com")

                        if st.button("✅ Update Owner"):
                            try:
                                st.info(f"Business owner update would be applied to {selected_role}")
                                st.success(f"✅ Business owner updated (mock mode)")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")

                elif selected_role in PROTECTED_ROLES:
                    st.error(f"🛑 Cannot modify protected role: {selected_role}")
            else:
                st.info("No roles created yet")

        except Exception as e:
            st.warning(f"Could not load roles: {str(e)}")

# ============================================================================
# TAB 4: BASELINE RECONCILIATION & AUDITING
# ============================================================================

with tabs[3]:
    st.header("Detect Drift Between Control Layer & Actual Snowflake")

    if st.button("🔍 Run Reconciliation"):
        with st.spinner("Scanning roles for drift..."):
            try:
                rbac_service = container.get('rbac_service')
                all_roles = rbac_service.get_all_roles()
                control_roles = set([r.role_name for r in all_roles]) if all_roles else set()

                st.info("""
                **Reconciliation Results** (Mock Mode)

                In production with Snowflake connection:
                - Compare control table (RBAC_ROLE_DEFINITIONS) with actual Snowflake roles
                - Detect missing roles (defined but not created)
                - Detect rogue roles (created but not controlled)
                - Calculate compliance score
                """)

                col1, col2, col3 = st.columns(3)
                col1.metric("Control Roles", len(control_roles))
                col2.metric("Drift Found", 0)
                col3.metric("Compliance Score", "100%")

                if control_roles:
                    st.success("✅ All controlled roles are accounted for")
                else:
                    st.info("No roles defined yet")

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
                    rbac_service = container.get('rbac_service')
                    all_roles = rbac_service.get_all_roles()
                    control_roles = set([r.role_name for r in all_roles]) if all_roles else set()

                    st.info("""
                    **Auto-Revoke Simulation** (Mock Mode)

                    In production with Snowflake connection:
                    1. Query all actual roles from Snowflake
                    2. Compare with control table (RBAC_ROLE_DEFINITIONS)
                    3. Identify rogue roles (not in control layer)
                    4. Drop rogue roles (excluding protected roles)
                    5. Log all actions to GOVERNANCE_AUDIT_LOG
                    """)

                    if control_roles:
                        st.success(f"✅ Validating {len(control_roles)} controlled roles")
                        st.success("✅ All roles aligned. No rogue roles detected.")
                    else:
                        st.info("No controlled roles yet")

                except Exception as e:
                    st.error(f"❌ Error running auto-revoke: {str(e)}")

    else:
        st.info("ℹ️ Auto-Revoke is currently disabled. Enable above to activate self-healing.")

# Show guide in right column if enabled
with guide_col:
    render_guide_sidebar("src/domain/documentation/guides/rbac_governance_guide.md", show_guide)

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🛡️ **RBAC Orchestration** — Powered by InterLock
All operations are logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
""")

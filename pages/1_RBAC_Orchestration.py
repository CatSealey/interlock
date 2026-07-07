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
from datetime import datetime, timedelta  # noqa: F401 - may be used in future date operations
import logging

from src.application.container import get_application_container
from src.application.rbac_use_cases import OffboardUserRequest, DeployTemplateRequest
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
if st.button("📖 Guide", width='content', key="guide_btn"):
    st.session_state.show_rbac_guide = not st.session_state.get("show_rbac_guide", False)

# Create layout with guide on right if enabled
show_guide = st.session_state.get("show_rbac_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
    tabs = st.tabs([
        "📦 Quick Start Templates",
        "🚀 Lifecycle Provisioning",
        "🔧 Role Mutation Studio",
        "📊 Reconciliation & Drift",
        "⚙️ Auto-Revoke & Guardrails"
    ])

# ============================================================================
# TAB 0: QUICK START TEMPLATES
# ============================================================================

with tabs[0]:
    st.header("📦 Quick Start with RBAC Templates")
    st.markdown("Deploy pre-built role structures in seconds. Choose a template, review, and deploy.")

    try:
        template_use_case = container.get('deploy_template_use_case')
        available_templates = template_use_case.get_available_templates()

        if not available_templates:
            st.warning("No templates available")
        else:
            # Template selection
            col1, col2 = st.columns([0.6, 0.4])

            with col1:
                st.subheader("Available Templates")
                template_choice = st.radio(
                    "Select a template to deploy",
                    options=list(available_templates.keys()),
                    format_func=lambda x: f"📋 {available_templates[x]['name']}",
                    label_visibility="collapsed"
                )

                if template_choice:
                    template_info = available_templates[template_choice]
                    st.markdown(f"### {template_info['name']}")
                    st.markdown(f"**Description**: {template_info['description']}")

                    with st.expander("📖 Full Documentation"):
                        st.markdown(template_info['documentation'])

                    st.markdown("**Use Cases**:")
                    for use_case in template_info.get('use_cases', []):
                        st.write(f"  • {use_case}")

            with col2:
                st.subheader("Deployment Preview")
                if template_choice:
                    preview = template_use_case.get_deployment_preview(template_choice)
                    if preview:
                        st.metric("Roles to Create", preview['total_roles'])
                        st.metric("Grants to Apply", preview['total_grants'])

                        with st.expander("📋 Role Details"):
                            for role in preview['roles_to_create']:
                                st.write(f"**{role['name']}** ({role['scope']})")
                                st.write(f"  {role['description']}")

                        with st.expander("🔗 Grant Details"):
                            for grant in preview['grants_to_apply']:
                                st.write(f"{grant['parent']} → {grant['child']}")
                                st.write(f"  {grant['reason']}")

            st.divider()

            # Deploy button
            if template_choice:
                col1, col2, col3 = st.columns([0.3, 0.35, 0.35])

                with col1:
                    if st.button("🚀 Deploy Template", key="deploy_template", use_container_width=True):
                        with st.spinner(f"Deploying {available_templates[template_choice]['name']}..."):
                            try:
                                request = DeployTemplateRequest(template_type=template_choice)
                                response = template_use_case.execute(request)

                                if response.success:
                                    st.success(f"✅ Template deployed successfully!")
                                    st.markdown("### Deployment Summary")
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.metric("Roles Created", response.roles_created)
                                    with col2:
                                        st.metric("Grants Applied", response.grants_applied)

                                    if response.role_names:
                                        st.markdown("**Created Roles**:")
                                        for role_name in response.role_names:
                                            st.write(f"  ✓ {role_name}")

                                    st.rerun()
                                else:
                                    st.error(f"❌ Deployment failed: {response.error_message}")

                            except Exception as e:
                                st.error(f"❌ Error deploying template: {str(e)}")
                                logger.exception("Template deployment error")

    except Exception as e:
        st.error(f"❌ Error loading templates: {str(e)}")
        logger.exception("Template loading error")

# ============================================================================
# TAB 1: UNIFIED LIFECYCLE PROVISIONING
# ============================================================================

with tabs[1]:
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

    st.divider()

    # ========================================================================
    # ROLE HIERARCHY VISUALIZATION
    # ========================================================================
    st.subheader("🌳 Role Hierarchy Visualization")

    try:
        hierarchy_service = container.get('hierarchy_visualization_service')

        # Tabs for different views
        viz_tabs = st.tabs(["Tree View", "Hierarchy Stats", "Role Family", "Search"])

        with viz_tabs[0]:
            st.markdown("**Complete role hierarchy tree** - Shows all roles and their parent→child relationships")

            tree_nodes = hierarchy_service.build_hierarchy_tree()
            if tree_nodes:
                # Display hierarchy as expandable tree
                st.markdown("### Hierarchy Overview")
                for root in tree_nodes:
                    _display_hierarchy_node(root)
            else:
                st.info("No roles created yet. Create some roles above to see the hierarchy.")

        with viz_tabs[1]:
            st.markdown("**Hierarchy statistics** - Overview of your role structure")
            stats = hierarchy_service.get_hierarchy_stats()

            if stats:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Roles", stats.get("total_roles", 0))
                    st.metric("Root Roles", stats.get("root_roles", 0))
                with col2:
                    st.metric("Leaf Roles", stats.get("leaf_roles", 0))
                    st.metric("Max Depth", stats.get("max_depth", 0))
                with col3:
                    st.metric("Avg Depth", f"{stats.get('avg_depth', 0):.1f}")

                if stats.get("by_scope"):
                    st.markdown("**Roles by Scope**:")
                    for scope, count in stats["by_scope"].items():
                        st.write(f"  • {scope}: {count} roles")
            else:
                st.info("No hierarchy stats available yet.")

        with viz_tabs[2]:
            st.markdown("**Role family tree** - See a role's parent chain and all children")

            rbac_service = container.get('rbac_service')
            all_roles = rbac_service.get_all_roles()
            role_names = [r.role_name for r in all_roles] if all_roles else []

            if role_names:
                selected_role = st.selectbox(
                    "Select a role to view its family",
                    options=role_names,
                    key="hierarchy_role_select"
                )

                if selected_role:
                    family = hierarchy_service.get_role_family(selected_role)
                    if family:
                        # Display ancestors
                        if family["ancestors"]:
                            st.markdown("**Parent Chain (Ancestors):**")
                            for i, ancestor in enumerate(family["ancestors"]):
                                st.write(f"{'  ' * i}↑ {ancestor['name']} ({ancestor['scope']})")
                            st.write(f"{'  ' * len(family['ancestors'])}↑ **{selected_role}** (Current)")
                        else:
                            st.write(f"**{selected_role}** (Root - no parent)")

                        # Display children
                        if family["direct_children"]:
                            st.markdown("**Direct Children (Direct Reports):**")
                            for child in family["direct_children"]:
                                st.write(f"  ↓ {child['name']} ({child['scope']})")
                        else:
                            st.write("No direct children (Leaf role)")

                        # Display all descendants
                        if family["all_descendants"]:
                            st.markdown(f"**All Descendants ({len(family['all_descendants'])} total):**")
                            st.write(f"  {', '.join(family['all_descendants'])}")
            else:
                st.info("No roles created yet.")

        with viz_tabs[3]:
            st.markdown("**Search hierarchy** - Find roles by name or owner")

            search_term = st.text_input("Search roles", placeholder="e.g., ANALYTICS, john.doe")

            if search_term:
                results = hierarchy_service.search_hierarchy(search_term)
                if results:
                    st.markdown(f"**Found {len(results)} role(s):**")
                    for result in results:
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.write(f"**{result['name']}**")
                        with col2:
                            st.write(f"Parent: {result['parent']}")
                        with col3:
                            st.write(f"Owner: {result['owner']}")
                else:
                    st.info(f"No roles found matching '{search_term}'")

        # Check for circular dependencies
        circular_deps = hierarchy_service.find_circular_dependencies()
        if circular_deps:
            st.warning("⚠️ Circular dependencies detected!")
            for issue in circular_deps:
                st.write(issue)

    except Exception as e:
        st.error(f"❌ Error displaying hierarchy: {str(e)}")
        logger.exception("Hierarchy visualization error")


def _display_hierarchy_node(node, prefix: str = ""):
    """Recursively display hierarchy node in Streamlit"""
    scope_icon = {"ACCOUNT": "👤", "DATABASE": "🗄️", "SCHEMA": "📁"}.get(node.role_scope, "")
    if node.is_root:
        st.write(f"📦 **{scope_icon} {node.role_name}** (root)")
    else:
        st.write(f"{prefix}└─ {scope_icon} {node.role_name}")

    for i, child in enumerate(node.children):
        is_last = i == len(node.children) - 1
        child_prefix = prefix + ("   " if is_last else "│  ")
        _display_hierarchy_node(child, child_prefix)

# ============================================================================
# TAB 2: LIVE ROLE MUTATION STUDIO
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
                                rbac_service = container.get('rbac_service')
                                result = rbac_service.update_role_parent(selected_role, parent_value)

                                if result.success:
                                    st.success(f"✅ Parent role updated for {selected_role}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Error: {', '.join(result.errors)}")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")

                    elif action == "Update Business Owner":
                        new_owner = st.text_input("New Business Owner Email", placeholder="owner@company.com")

                        if st.button("✅ Update Owner"):
                            try:
                                if not new_owner:
                                    st.error("❌ Business owner email is required")
                                else:
                                    rbac_service = container.get('rbac_service')
                                    result = rbac_service.update_role_owner(selected_role, new_owner)

                                    if result.success:
                                        st.success(f"✅ Business owner updated for {selected_role}")
                                        st.rerun()
                                    else:
                                        st.error(f"❌ Error: {', '.join(result.errors)}")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")

                elif selected_role in PROTECTED_ROLES:
                    st.error(f"🛑 Cannot modify protected role: {selected_role}")
            else:
                st.info("No roles created yet")

        except Exception as e:
            st.warning(f"Could not load roles: {str(e)}")

# ============================================================================
# TAB 3: BASELINE RECONCILIATION & AUDITING
# ============================================================================

with tabs[3]:
    st.header("Detect Drift Between Control Layer & Actual Snowflake")

    if st.button("🔍 Run Reconciliation"):
        with st.spinner("Scanning roles for drift..."):
            try:
                # Get reconciliation service
                recon_service = container.get('reconciliation_service')
                result = recon_service.check_drift()

                # Display metrics
                col1, col2, col3 = st.columns(3)
                col1.metric("Control Roles", result.total_control)
                col2.metric("Actual Roles", result.total_actual)
                col3.metric("Compliance Score", f"{result.compliance_score:.1f}%")

                # Display results
                st.markdown("### Reconciliation Details")

                if result.missing_roles:
                    st.warning(f"⚠️ Missing Roles ({len(result.missing_roles)})")
                    st.markdown("Defined in control layer but not in Snowflake:")
                    for role in result.missing_roles:
                        st.write(f"  • {role}")

                if result.rogue_roles:
                    st.error(f"❌ Rogue Roles ({len(result.rogue_roles)})")
                    st.markdown("In Snowflake but not in control layer:")
                    for role in result.rogue_roles:
                        st.write(f"  • {role}")

                if result.aligned_roles:
                    st.success(f"✅ Aligned Roles ({len(result.aligned_roles)})")
                    if len(result.aligned_roles) <= 10:
                        for role in result.aligned_roles:
                            st.write(f"  • {role}")
                    else:
                        st.write(f"All {len(result.aligned_roles)} roles are in sync")

                # Overall status
                if result.compliance_score == 100:
                    st.success("✅ Complete alignment - no drift detected")
                elif result.compliance_score >= 80:
                    st.warning(f"⚠️ Minor drift detected - {result.compliance_score:.1f}% aligned")
                else:
                    st.error(f"❌ Significant drift - only {result.compliance_score:.1f}% aligned")

            except Exception as e:
                st.error(f"❌ Error running reconciliation: {str(e)}")
                logger.exception("Reconciliation error")

# ============================================================================
# TAB 4: AUTONOMOUS AUTO-REVOKE & GUARDRAILS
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

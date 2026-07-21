"""Database Role Governance Tab - Automated Standardized Access Control"""

import logging
import streamlit as st
from typing import Dict, Optional
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.rbac.governance_models import GovLayer

logger = logging.getLogger(__name__)

class DatabaseRoleGovernanceTab(StreamlitComponent):
    """Component for managing automated database roles and standardized governance"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self.repo = self.container.get("governance_repository")
        self.service = self.container.get("database_role_service")

    def render(self) -> None:
        """Render the Database Role Governance interface"""
        st.markdown("#### 🛡️ Database Role Governance")
        st.caption("Automate standardized database roles and access control inheritance across your data platform.")

        # Initialize Tables if requested
        if st.sidebar.button("🛠️ Initialize Governance Tables", help="Create the necessary control tables in INTERLOCK_DB if missing"):
            if self.repo.initialize_governance_tables():
                st.toast("✅ Governance tables initialized successfully.")
            else:
                st.error("❌ Failed to initialize governance tables.")

        tab_discovery, tab_matrix, tab_deployment = st.tabs([
            "🔍 Database Discovery", 
            "📈 Privilege Matrix", 
            "🚀 Standardized Deployment"
        ])

        with tab_discovery:
            self._render_discovery()

        with tab_matrix:
            self._render_matrix()

        with tab_deployment:
            self._render_deployment()

    def _render_discovery(self) -> None:
        """Render the database discovery and role deployment section"""
        st.markdown("##### 🔍 Database Roles Overview")
        st.info("Deploy standardized database and schema roles to your databases. Monitor and repair role deployments.")

        managed = {db.database_name for db in self.repo.get_managed_databases()}
        unmanaged = set(self.repo.get_unmanaged_databases())
        all_databases = sorted(list(managed | unmanaged))

        if not all_databases:
            st.warning("No databases available.")
            return

        # Get permission counts
        perm_counts = self.repo.get_permission_counts()

        # Create table header
        col_status, col_db, col_db_roles, col_db_grants, col_db_perms, col_schema_roles, col_schema_grants, col_schema_perms, col_nonstd, col_actions = st.columns([0.5, 1.3, 1, 1, 1, 1, 1, 1, 1, 1.5])
        with col_status:
            st.markdown("**Status**")
        with col_db:
            st.markdown("**Database**")
        with col_db_roles:
            st.markdown("**DB Roles**")
        with col_db_grants:
            st.markdown("**DB Grants**")
        with col_db_perms:
            st.markdown("**DB Perms**")
        with col_schema_roles:
            st.markdown("**Schema Roles**")
        with col_schema_grants:
            st.markdown("**Schema Grants**")
        with col_schema_perms:
            st.markdown("**Schema Perms**")
        with col_nonstd:
            st.markdown("**Non-Standard**")
        with col_actions:
            st.markdown("**Actions**")

        st.divider()

        # Create table rows
        for idx, db_name in enumerate(all_databases):
            col_status, col_db, col_db_roles, col_db_grants, col_db_perms, col_schema_roles, col_schema_grants, col_schema_perms, col_nonstd, col_actions = st.columns([0.5, 1.3, 1, 1, 1, 1, 1, 1, 1, 1.5])

            # Get comprehensive status
            status_info = self.service.get_database_role_status(db_name)

            if not status_info:
                continue

            status_type = status_info['status']
            is_managed = db_name in managed

            # Determine status icon
            if not is_managed:
                status_icon = "📤"  # Ready to deploy (unmanaged)
            elif status_type == "dropped":
                status_icon = "🧹"
            elif status_type == "ok":
                status_icon = "✅"
            elif status_type == "non_standard":
                status_icon = "🔴"
            elif status_type == "partial":
                status_icon = "⚠️"
            else:  # missing
                status_icon = "❌"

            # Status column
            with col_status:
                if not is_managed:
                    st.caption(f"{status_icon} Unmanaged")
                else:
                    st.caption(status_icon)

            # Database name
            with col_db:
                st.caption(db_name)

            # DB Roles count
            with col_db_roles:
                if status_type != "dropped":
                    present, total = status_info['db_roles_count']
                    color = "✓" if present == total else "⚠️"
                    st.caption(f"{color} {present}/{total}")
                else:
                    st.caption("N/A")

            # DB Grants status
            with col_db_grants:
                if status_type != "dropped":
                    db_grants = status_info['db_grants_exist']
                    if db_grants:
                        present = sum(1 for v in db_grants.values() if v)
                        total = len(db_grants)
                        color = "✓" if present == total else "⚠️"
                        st.caption(f"{color} {present}/{total}")
                    else:
                        st.caption("—")
                else:
                    st.caption("N/A")

            # DB Permissions (configured in DB_ROLE_PERMISSIONS)
            with col_db_perms:
                if status_type != "dropped":
                    db_total = perm_counts['db_total']
                    if is_managed:
                        db_present = perm_counts['db_roles_with_perms']
                    else:
                        db_present = 0  # Unmanaged - no permissions deployed
                    color = "✓" if db_present == db_total else "⚠️"
                    st.caption(f"{color} {db_present}/{db_total}")
                else:
                    st.caption("N/A")

            # Schema Roles count
            with col_schema_roles:
                if status_type != "dropped":
                    present, total = status_info['schema_roles_count']
                    color = "✓" if present == total else "⚠️"
                    st.caption(f"{color} {present}/{total}")
                else:
                    st.caption("N/A")

            # Schema Grants status
            with col_schema_grants:
                if status_type != "dropped":
                    schema_grants = status_info['schema_grants_exist']
                    if schema_grants:
                        present = sum(1 for v in schema_grants.values() if v)
                        total = len(schema_grants)
                        color = "✓" if present == total else "⚠️"
                        st.caption(f"{color} {present}/{total}")
                    else:
                        st.caption("—")
                else:
                    st.caption("N/A")

            # Schema Permissions (configured in DB_ROLE_PERMISSIONS)
            with col_schema_perms:
                if status_type != "dropped":
                    schema_total = perm_counts['schema_total']
                    if is_managed:
                        schema_present = perm_counts['schema_roles_with_perms']
                    else:
                        schema_present = 0  # Unmanaged - no permissions deployed
                    color = "✓" if schema_present == schema_total else "⚠️"
                    st.caption(f"{color} {schema_present}/{schema_total}")
                else:
                    st.caption("N/A")

            # Non-Standard items count
            with col_nonstd:
                if status_type != "dropped":
                    non_std_roles = len(status_info.get('non_standard_roles', []))
                    non_std_grants = len(status_info.get('non_standard_grants', []))
                    total_non_std = non_std_roles + non_std_grants

                    if total_non_std > 0:
                        st.caption(f"⚠️ {total_non_std}")
                    else:
                        st.caption("✓ 0")
                else:
                    st.caption("N/A")

            # Action buttons
            with col_actions:
                button_cols = st.columns(3)

                # Deploy button (not shown if dropped or ok)
                if status_type not in ("dropped", "ok"):
                    with button_cols[0]:
                        if st.button(
                            "Deploy",
                            key=f"deploy_{idx}_{db_name}",
                            width="stretch"
                        ):
                            self._show_deploy_confirmation(db_name, status_info)

                # Standardize button (only if non-standard roles/grants exist)
                if status_type == "non_standard":
                    with button_cols[1]:
                        if st.button(
                            "Standardize",
                            key=f"standardize_{idx}_{db_name}",
                            width="stretch"
                        ):
                            self._show_standardize_confirmation(db_name, status_info)

                # Offboard button (always visible)
                with button_cols[2]:
                    if st.button(
                        "Offboard",
                        key=f"offboard_{idx}_{db_name}",
                        width="stretch"
                    ):
                        self._show_offboard_confirmation(db_name)

    def _render_matrix(self) -> None:
        """Render the standardized model configuration with editing capabilities"""
        st.markdown("##### 📊 Standardization Blueprint")
        st.caption("Define the account-wide standard database and schema roles that get deployed to every managed database.")

        # Tabs for different views
        tab_model, tab_audit = st.tabs([
            "🎯 Standardized Model",
            "📋 Audit Trail"
        ])

        with tab_model:
            self._render_model_editor()

        with tab_audit:
            self._render_audit_trail()

    def _render_model_editor(self) -> None:
        """Render standardized model configuration in table format"""
        from src.domain.rbac.standard_model import STANDARD_ACCESS_LEVELS

        roles = self.repo.get_standardized_roles_config()
        grants = self.repo.get_standardized_grants_config()

        if not roles or not grants:
            st.warning("Standardized model not configured")
            return

        # Build roles table
        st.markdown("#### 📋 Standardized Roles")
        self._render_roles_table(roles, grants)

        st.divider()

        # Add new role form
        with st.expander("➕ Add New Role with Grants"):
            col1, col2 = st.columns(2)
            with col1:
                layer = st.selectbox("Type", ["DATABASE", "SCHEMA"], key="new_role_layer")
                role_level = st.selectbox("Level", STANDARD_ACCESS_LEVELS, key="new_role_level")
            with col2:
                description = st.text_input("Description", key="new_role_desc")
                reason = st.text_input("Reason for Change", key="new_role_reason")

            # Get available parent roles for grants
            available_parents = [r for r in roles if (r.get('LAYER') or r.get('layer')) == layer]
            parent_options = [r.get('ROLE_LEVEL') or r.get('role_level') for r in available_parents]

            st.markdown("**Configure Grants (optional)**")
            selected_grants = []
            for parent_level in parent_options:
                if parent_level != role_level:
                    if st.checkbox(f"Grant to {parent_level}", key=f"grant_to_{parent_level}"):
                        selected_grants.append(parent_level)

            if st.button("✅ Add Role", type="primary", width="stretch"):
                if role_level and role_level not in [r.get('ROLE_LEVEL') or r.get('role_level') for r in roles if (r.get('LAYER') or r.get('layer')) == layer]:
                    role_id = f"{layer[0:3]}_{role_level}"
                    if self.repo.save_standardized_role(role_id, layer, role_level, description, True, reason):
                        # Add grants if selected
                        for parent_level in selected_grants:
                            grant_id = f"GRANT_{layer[0:3]}_{''.join([r.get('ROLE_ID') or r.get('role_id') for r in roles if (r.get('ROLE_LEVEL') or r.get('role_level')) == role_level])}"
                            self.repo.save_standardized_grant(grant_id, layer, role_level, parent_level, f"{role_level} grants to {parent_level}", True, reason)
                        st.success(f"✅ Added {layer} role: {role_level}")
                        st.rerun()
                    else:
                        st.error("Failed to add role")
                else:
                    st.error("Level required and must be unique for this type")

    def _render_roles_table(self, roles: list, grants: list) -> None:
        """Render roles in a compact table format"""
        # Build a mapping of role level to its parents for path building
        parents_map = {}
        for grant in grants:
            grant_layer = grant.get('LAYER') or grant.get('layer')
            child = grant.get('CHILD_LEVEL') or grant.get('child_level')
            parent = grant.get('PARENT_LEVEL') or grant.get('parent_level')

            key = (grant_layer, child)
            if key not in parents_map:
                parents_map[key] = []
            parents_map[key].append(parent)

        # Display table header (compact)
        col1, col2, col3, col4, col5, col6, col7 = st.columns([0.7, 0.8, 0.9, 1.8, 1.8, 0.7, 1.1])
        with col1:
            st.markdown("<small><b>Layer</b></small>", unsafe_allow_html=True)
        with col2:
            st.markdown("<small><b>Level</b></small>", unsafe_allow_html=True)
        with col3:
            st.markdown("<small><b>Role ID</b></small>", unsafe_allow_html=True)
        with col4:
            st.markdown("<small><b>Grants</b></small>", unsafe_allow_html=True)
        with col5:
            st.markdown("<small><b>Permissions</b></small>", unsafe_allow_html=True)
        with col6:
            st.markdown("<small><b>Status</b></small>", unsafe_allow_html=True)
        with col7:
            st.markdown("<small><b>Actions</b></small>", unsafe_allow_html=True)

        st.divider()

        # Display rows
        for role in roles:
            layer = role.get('LAYER') or role.get('layer')
            level = role.get('ROLE_LEVEL') or role.get('role_level')
            role_id = role.get('ROLE_ID') or role.get('role_id')
            is_active = role.get('IS_ACTIVE') or role.get('is_active')
            description = role.get('DESCRIPTION') or role.get('description') or ""

            # Build hierarchy path from top (OWNER) down to this role
            hierarchy_path = self._build_hierarchy_path(level, layer, parents_map)

            # Get assigned permissions for this role (or fallback to level privileges)
            assigned_permissions = self.repo.get_role_permissions(role_id)
            privileges = assigned_permissions if assigned_permissions else self.repo.get_privileges_for_level(layer, level)

            col1, col2, col3, col4, col5, col6, col7 = st.columns([0.7, 0.8, 0.9, 1.8, 1.8, 0.7, 1.1])

            with col1:
                st.markdown(f"<small>{layer}</small>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"<small>{level}</small>", unsafe_allow_html=True)
            with col3:
                st.markdown(f"<small>`{role_id}`</small>", unsafe_allow_html=True)
            with col4:
                # Grants column - shows hierarchy path
                if hierarchy_path:
                    st.markdown(f"<small>{hierarchy_path}</small>", unsafe_allow_html=True)
                else:
                    st.markdown("<small>—</small>", unsafe_allow_html=True)
            with col5:
                # Permissions column - direct list
                if privileges:
                    perms_list = []
                    for p in privileges:
                        priv = p.get('PRIVILEGE') or p.get('privilege')
                        obj_type = p.get('CHILD_OBJECT_TYPE') or p.get('child_object_type')
                        if obj_type:
                            perms_list.append(f"{priv} ({obj_type})")
                        else:
                            perms_list.append(priv)
                    perms_display = "<br>".join([f"{perm}" for perm in perms_list])
                    st.markdown(f"<small>{perms_display}</small>", unsafe_allow_html=True)
                else:
                    st.markdown("<small>—</small>", unsafe_allow_html=True)
            with col6:
                status = "🟢" if is_active else "🔴"
                st.markdown(f"<small>{status}</small>", unsafe_allow_html=True)
            with col7:
                # Action buttons in a row
                action_col1, action_col2, action_col3 = st.columns(3, gap="small")
                with action_col1:
                    if st.button("✏️", key=f"edit_{role_id}", help="Edit role"):
                        self._show_edit_role_dialog(role_id, layer, level, description, is_active, privileges)
                with action_col2:
                    if not is_active:
                        if st.button("✓", key=f"activate_{role_id}", help="Activate"):
                            if self.repo.toggle_standardized_role_active(role_id, True, "User activated via UI"):
                                st.rerun()
                    else:
                        if st.button("🔇", key=f"deactivate_{role_id}", help="Deactivate"):
                            if self.repo.toggle_standardized_role_active(role_id, False, "User deactivated via UI"):
                                st.rerun()
                with action_col3:
                    if st.button("🗑️", key=f"del_role_{role_id}", help="Delete"):
                        if self.repo.delete_standardized_role(role_id, "User deleted via UI"):
                            st.rerun()

    def _show_edit_role_dialog(self, role_id: str, layer: str, level: str, description: str, is_active: bool, privileges: list) -> None:
        """Show dialog to edit a standardized role"""
        @st.dialog("Edit Role", width="large")
        def edit_dialog():
            st.markdown(f"## Edit {layer} Role: {level}")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### Basic Info")
                new_level = st.text_input("Level", value=level, key=f"edit_level_{role_id}", disabled=True)
                new_description = st.text_area("Description", value=description, key=f"edit_desc_{role_id}", height=80)

            with col2:
                st.markdown("### Permissions")
                st.caption(f"Select permissions for {level}:")

                # Get all available permissions for this layer/level
                available_perms = self.repo.get_privileges_for_level(layer, level)
                assigned_perm_strs = set()
                for p in privileges:
                    priv = p.get('PRIVILEGE') or p.get('privilege')
                    obj = p.get('CHILD_OBJECT_TYPE') or p.get('child_object_type') or ""
                    assigned_perm_strs.add((priv, obj))

                selected_perms = []
                for perm in available_perms:
                    priv = perm.get('PRIVILEGE') or perm.get('privilege')
                    obj_type = perm.get('CHILD_OBJECT_TYPE') or perm.get('child_object_type') or ""
                    priv_type = perm.get('PRIVILEGE_TYPE') or perm.get('privilege_type')

                    label = f"{priv}" + (f" ({obj_type})" if obj_type else "")
                    is_checked = (priv, obj_type) in assigned_perm_strs

                    if st.checkbox(label, value=is_checked, key=f"perm_{role_id}_{priv}_{obj_type}"):
                        selected_perms.append((priv, obj_type, priv_type))

            st.divider()

            reason = st.text_input("Reason for Change", key=f"edit_reason_{role_id}")

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Cancel", width="stretch"):
                    st.rerun()
            with col2:
                st.empty()
            with col3:
                if st.button("✅ Save Changes", type="primary", width="stretch"):
                    success = True

                    # Update role info if description changed
                    if new_description != description:
                        if not self.repo.save_standardized_role(role_id, layer, level, new_description, is_active, reason or "User edited description"):
                            success = False

                    # Update permissions
                    if success:
                        # Clear existing permissions
                        self.repo.delete_role_permissions(role_id)

                        # Add new permissions
                        for priv, obj_type, priv_type in selected_perms:
                            if not self.repo.save_role_permission(role_id, priv, obj_type, priv_type):
                                success = False

                    if success:
                        st.success(f"✅ Updated role")
                        st.rerun()
                    else:
                        st.error("Failed to save role or permissions")

        edit_dialog()

    def _build_hierarchy_path(self, level: str, layer: str, parents_map: Dict) -> str:
        """Build the full hierarchy path from OWNER down to the current level"""
        # Find all paths from OWNER to this role
        def find_path(current_level, target_level, layer, parents_map, visited=None):
            if visited is None:
                visited = set()

            if current_level == target_level:
                return [current_level]

            if current_level in visited:
                return None

            visited.add(current_level)

            # Find children of current_level (roles that have current_level as parent)
            for (check_layer, child), parents in parents_map.items():
                if check_layer == layer and current_level in parents:
                    path = find_path(child, target_level, layer, parents_map, visited.copy())
                    if path:
                        return [current_level] + path

            return None

        # Start from OWNER and build path down
        path = find_path('OWNER', level, layer, parents_map)

        if path:
            return " → ".join(path)

        # If no path found (shouldn't happen), return empty
        return ""

    def _render_audit_trail(self) -> None:
        """Render audit trail of standardized model changes"""
        st.markdown("#### Change History")
        st.caption("Track all modifications to the standardized model.")

        audit = self.repo.get_standardized_audit_trail(limit=100)

        if not audit:
            st.caption("No changes recorded.")
            return

        # Display in a table
        audit_data = []
        for entry in audit:
            audit_data.append({
                "Type": entry.get('OBJECT_TYPE') or entry.get('object_type'),
                "ID": entry.get('OBJECT_ID') or entry.get('object_id'),
                "Action": entry.get('ACTION') or entry.get('action'),
                "Changed By": entry.get('CHANGED_BY') or entry.get('changed_by'),
                "When": entry.get('CHANGED_AT') or entry.get('changed_at'),
                "Reason": entry.get('REASON') or entry.get('reason') or "—"
            })

        st.dataframe(audit_data, width="stretch")

    def _show_deploy_confirmation(self, db_name: str, status_info: Optional[Dict]) -> None:
        """Show confirmation dialog for deploying roles"""
        @st.dialog("Deploy Standardized Roles", width="large")
        def deploy_dialog():
            st.markdown(f"## Deploy Standardized Roles to {db_name}")

            if status_info:
                st.markdown("### Standardized Model:")
                st.markdown("**Database Roles:** OWNER, WRITER, READER, METADATA")
                st.markdown("**Schema Roles:** OWNER, WRITER, READER, METADATA")

                st.markdown("### Current State:")
                db_present, db_total = status_info['db_roles_count']
                schema_present, schema_total = status_info['schema_roles_count']
                st.markdown(f"- Database Roles: {db_present}/{db_total}")
                st.markdown(f"- Schema Roles: {schema_present}/{schema_total}")

                st.markdown("### Will Create/Fix:")
                db_to_create = db_total - db_present
                schema_to_create = schema_total - schema_present
                st.markdown(f"- {db_to_create} database role(s)")
                st.markdown(f"- {schema_to_create} schema role(s)")
                st.markdown("- All role hierarchy grants")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Cancel", width="stretch"):
                    st.rerun()
            with col2:
                if st.button("✓ Deploy", type="primary", width="stretch"):
                    with st.spinner(f"Deploying standardized roles to {db_name}..."):
                        if self.service.deploy_database_governance(db_name):
                            # Mark as managed if not already
                            self.repo.update_managed_database(db_name, True)
                            st.success(f"Successfully deployed standardized roles to {db_name}")
                            st.rerun()
                        else:
                            st.error(f"Failed to deploy roles to {db_name}. Check logs.")

        deploy_dialog()

    def _show_standardize_confirmation(self, db_name: str, status_info: Dict) -> None:
        """Show confirmation dialog for standardizing (removing non-standard roles/grants)"""
        @st.dialog("Standardize to Model", width="large")
        def standardize_dialog():
            st.markdown(f"## Standardize {db_name}")
            st.markdown("### Current Non-Standard Items:")

            non_standard_roles = status_info.get('non_standard_roles', [])
            non_standard_grants = status_info.get('non_standard_grants', [])

            if non_standard_roles:
                st.markdown("**Non-Standard Roles:**")
                for role in sorted(non_standard_roles):
                    st.markdown(f"- `{role}`")

            if non_standard_grants:
                st.markdown("**Non-Standard Grants:**")
                for parent, child in sorted(non_standard_grants):
                    st.markdown(f"- `{child}` → `{parent}`")

            st.markdown("### Actions:")
            st.markdown(f"- Delete {len(non_standard_roles)} non-standard role(s)")
            st.markdown(f"- Remove {len(non_standard_grants)} non-standard grant(s)")
            st.markdown("- Ensure all standardized roles and grants are present")

            st.warning(f"⚠️ This will delete {len(non_standard_roles)} role(s) and remove {len(non_standard_grants)} grant(s)")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Cancel", width="stretch"):
                    st.rerun()
            with col2:
                if st.button("✓ Standardize", type="primary", width="stretch"):
                    with st.spinner(f"Standardizing {db_name}..."):
                        client = self.container.get("snowflake_client")
                        success = True

                        # Deploy standard roles and grants
                        if not self.service.deploy_database_governance(db_name):
                            success = False
                            st.error("Failed to deploy standard roles")

                        # Remove non-standard grants
                        for parent, child in non_standard_grants:
                            revoke_sql = f"REVOKE DATABASE ROLE {db_name}.{child} FROM DATABASE ROLE {db_name}.{parent}"
                            _, err = client.execute(revoke_sql)
                            if err:
                                logger.error(f"Error revoking grant {child} from {parent}: {err}")
                                success = False

                        # Delete non-standard roles
                        for role in non_standard_roles:
                            _, err = client.execute(f"DROP DATABASE ROLE IF EXISTS {db_name}.{role}")
                            if err:
                                logger.error(f"Error deleting role {role}: {err}")
                                success = False

                        if success:
                            st.success(f"Successfully standardized {db_name}")
                            st.rerun()
                        else:
                            st.error("Standardization completed with errors. Check logs.")

        standardize_dialog()

    def _show_offboard_confirmation(self, db_name: str) -> None:
        """Show confirmation dialog for offboarding"""
        @st.dialog("Confirm Offboarding", width="large")
        def offboard_dialog():
            st.markdown(f"## Offboard {db_name}?")
            st.markdown("""
            **What happens when you offboard:**
            - 🗑️ All standardized database roles **WILL be deleted**
            - 🗑️ All role grants **WILL be revoked**
            - 🗑️ All permissions **WILL be revoked**
            - ✅ Database will be removed from governance tracking
            - ✅ No data is affected (only roles and grants)

            **This action cannot be undone. The roles must be redeployed to restore governance.**
            """)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Cancel", width="stretch"):
                    st.rerun()
            with col2:
                if st.button("✓ Confirm Offboard & Cleanup", type="primary", width="stretch"):
                    with st.spinner(f"Offboarding {db_name}..."):
                        client = self.container.get("snowflake_client")
                        success = True

                        # Get all roles that need to be deleted
                        cursor, err = client.execute(f"SHOW DATABASE ROLES IN {db_name}")
                        if not err and cursor:
                            roles_to_delete = []
                            for row in cursor.fetchall():
                                role_name = row.get('name') or row.get('NAME')
                                if role_name:
                                    roles_to_delete.append(role_name)

                            # Delete each role (cascades to revoke grants and permissions)
                            for role_name in roles_to_delete:
                                drop_sql = f"DROP DATABASE ROLE IF EXISTS {db_name}.{role_name}"
                                _, err = client.execute(drop_sql)
                                if err:
                                    logger.error(f"Error deleting role {role_name}: {err}")
                                    success = False

                        # Remove from governance tracking
                        if success and self.repo.update_managed_database(db_name, False):
                            st.success(f"✅ Offboarded {db_name} and cleaned up all roles, grants, and permissions")
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to offboard {db_name}. Check logs for details.")

        offboard_dialog()

    def _check_dropped_databases(self) -> None:
        """Check for databases that have been dropped from Snowflake but still in control table"""
        try:
            managed = {db.database_name for db in self.repo.get_managed_databases()}
            if not managed:
                return

            # Get actual databases from Snowflake
            cursor, err = self.container.get("snowflake_client").execute("SHOW DATABASES")
            if err or not cursor:
                return

            actual_dbs = set()
            for row in cursor.fetchall():
                name = row.get('NAME') or row.get('name')
                if name:
                    actual_dbs.add(name)

            # Find dropped databases
            dropped = managed - actual_dbs
            if not dropped:
                return

            # Show warning and cleanup option
            st.warning(f"⚠️ Detected {len(dropped)} dropped database(s) in control table")
            st.markdown(f"**Dropped databases:** {', '.join(sorted(dropped))}")

            if st.button("🧹 Clean Up Dropped Databases", type="primary"):
                with st.spinner("Removing dropped databases from control table..."):
                    success_count = 0
                    for db_name in dropped:
                        if self.repo.update_managed_database(db_name, False):
                            success_count += 1

                    st.success(f"Removed {success_count} dropped database(s)")
                    st.rerun()

        except Exception as e:
            logger.warning(f"Error checking for dropped databases: {str(e)}")

    def _render_deployment(self) -> None:
        """Render the DDL generation and enforcement interface"""
        st.markdown("##### 🚀 Standardized Deployment Plan")
        
        managed = self.repo.get_managed_databases()
        if not managed:
            st.info("No databases are currently under management. Go to 'Database Discovery' to onboard them.")
            return

        target_db = st.selectbox("Select Target Database", [d.database_name for d in managed])
        
        if target_db:
            plan = self.service.calculate_deployment_plan(target_db)
            
            with st.expander("📋 View Generated DDL Plan", expanded=True):
                if plan:
                    st.code("\n".join(plan), language="sql")
                else:
                    st.info("No DDL required or plan is empty.")

            col1, col2 = st.columns([1, 4])
            with col1:
                if plan and st.button("🔥 Execute Deployment", type="primary"):
                    with st.spinner(f"Enforcing governance on {target_db}..."):
                        if self.service.deploy_database_governance(target_db):
                            st.success(f"Successfully deployed standardized roles to {target_db}")
                        else:
                            st.error(f"Deployment failed for {target_db}. Check logs.")

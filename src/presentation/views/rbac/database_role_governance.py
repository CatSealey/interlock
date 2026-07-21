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

        # Create table header
        col_status, col_db, col_db_roles, col_db_grants, col_schema_roles, col_schema_grants, col_nonstd, col_actions = st.columns([0.7, 1.5, 1.2, 1.2, 1.2, 1.2, 1.2, 2])
        with col_status:
            st.markdown("**Status**")
        with col_db:
            st.markdown("**Database**")
        with col_db_roles:
            st.markdown("**DB Roles**")
        with col_db_grants:
            st.markdown("**DB Grants**")
        with col_schema_roles:
            st.markdown("**Schema Roles**")
        with col_schema_grants:
            st.markdown("**Schema Grants**")
        with col_nonstd:
            st.markdown("**Non-Standard**")
        with col_actions:
            st.markdown("**Actions**")

        st.divider()

        # Create table rows
        for db_name in all_databases:
            col_status, col_db, col_db_roles, col_db_grants, col_schema_roles, col_schema_grants, col_nonstd, col_actions = st.columns([0.7, 1.5, 1.2, 1.2, 1.2, 1.2, 1.2, 2])

            # Get comprehensive status
            status_info = self.service.get_database_role_status(db_name)

            if not status_info:
                continue

            status_type = status_info['status']

            # Determine status icon
            if status_type == "dropped":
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
                            key=f"deploy_{db_name}",
                            use_container_width=True
                        ):
                            self._show_deploy_confirmation(db_name, status_info)

                # Standardize button (only if non-standard roles/grants exist)
                if status_type == "non_standard":
                    with button_cols[1]:
                        if st.button(
                            "Standardize",
                            key=f"standardize_{db_name}",
                            use_container_width=True
                        ):
                            self._show_standardize_confirmation(db_name, status_info)

                # Offboard button (always visible)
                with button_cols[2]:
                    if st.button(
                        "Offboard",
                        key=f"offboard_{db_name}",
                        use_container_width=True
                    ):
                        self._show_offboard_confirmation(db_name)

    def _render_matrix(self) -> None:
        """Render the standardized model configuration with editing capabilities"""
        st.markdown("##### 📊 Standardization Blueprint")
        st.caption("Configure the account-wide standard database and schema roles with their inheritance hierarchy.")

        # Tabs for different views
        tab_roles, tab_grants, tab_audit = st.tabs([
            "🎯 Standardized Roles",
            "⛓️ Role Hierarchy",
            "📋 Audit Trail"
        ])

        with tab_roles:
            self._render_roles_editor()

        with tab_grants:
            self._render_grants_editor()

        with tab_audit:
            self._render_audit_trail()

    def _render_roles_editor(self) -> None:
        """Render editable roles configuration"""
        st.markdown("#### Database and Schema Roles")
        st.caption("Define which roles should exist in every standardized database.")

        roles = self.repo.get_standardized_roles_config()

        if not roles:
            st.warning("No standardized roles configured.")
            return

        # Display roles by layer
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**DATABASE Roles**")
            db_roles = [r for r in roles if r.get('LAYER') == 'DATABASE' or r.get('layer') == 'DATABASE']
            self._display_roles_table(db_roles, 'DATABASE')

        with col2:
            st.markdown("**SCHEMA Roles**")
            schema_roles = [r for r in roles if r.get('LAYER') == 'SCHEMA' or r.get('layer') == 'SCHEMA']
            self._display_roles_table(schema_roles, 'SCHEMA')

        st.divider()

        # Add new role
        st.markdown("#### Add New Role")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            layer = st.selectbox("Layer", ["DATABASE", "SCHEMA"], key="new_role_layer")
        with col2:
            role_level = st.text_input("Role Level", key="new_role_level", placeholder="e.g., ANALYST")
        with col3:
            description = st.text_input("Description", key="new_role_desc")
        with col4:
            reason = st.text_input("Reason for Change", key="new_role_reason")

        if st.button("Add Role", type="primary", use_container_width=True):
            if role_level:
                import uuid
                role_id = f"ROLE_{uuid.uuid4().hex[:8].upper()}"
                if self.repo.save_standardized_role(role_id, layer, role_level, description, True, reason):
                    st.success(f"✅ Added {layer} role: {role_level}")
                    st.rerun()
                else:
                    st.error("Failed to add role")
            else:
                st.error("Role Level is required")

    def _display_roles_table(self, roles: list, layer: str) -> None:
        """Display roles in a table with edit/delete options"""
        if not roles:
            st.caption("—")
            return

        for role in roles:
            role_id = role.get('ROLE_ID') or role.get('role_id')
            level = role.get('ROLE_LEVEL') or role.get('role_level')
            description = role.get('DESCRIPTION') or role.get('description') or ""
            is_active = role.get('IS_ACTIVE') or role.get('is_active')

            col1, col2, col3, col4 = st.columns([1, 2, 2, 1])
            with col1:
                st.caption(f"**{level}**")
            with col2:
                st.caption(description)
            with col3:
                status = "🟢 Active" if is_active else "🔴 Inactive"
                st.caption(status)
            with col4:
                if st.button("🗑️", key=f"del_role_{role_id}", help=f"Delete {level}"):
                    if self.repo.delete_standardized_role(role_id, "User deleted via UI"):
                        st.success(f"Deleted {level}")
                        st.rerun()
                    else:
                        st.error(f"Failed to delete {level}")

    def _render_grants_editor(self) -> None:
        """Render editable grants configuration"""
        st.markdown("#### Role Hierarchy (Inheritance)")
        st.caption("Define how roles inherit permissions from other roles.")

        grants = self.repo.get_standardized_grants_config()

        if not grants:
            st.warning("No grants configured.")
            return

        # Display grants by layer
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**DATABASE Role Hierarchy**")
            db_grants = [g for g in grants if g.get('LAYER') == 'DATABASE' or g.get('layer') == 'DATABASE']
            self._display_grants_table(db_grants, 'DATABASE')

        with col2:
            st.markdown("**SCHEMA Role Hierarchy**")
            schema_grants = [g for g in grants if g.get('LAYER') == 'SCHEMA' or g.get('layer') == 'SCHEMA']
            self._display_grants_table(schema_grants, 'SCHEMA')

        st.divider()

        # Add new grant
        st.markdown("#### Add New Grant")
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            layer = st.selectbox("Layer", ["DATABASE", "SCHEMA"], key="new_grant_layer")
        with col2:
            child = st.text_input("Child Role", key="new_grant_child", placeholder="e.g., READER")
        with col3:
            parent = st.text_input("Parent Role", key="new_grant_parent", placeholder="e.g., OWNER")
        with col4:
            description = st.text_input("Description", key="new_grant_desc")
        with col5:
            reason = st.text_input("Reason", key="new_grant_reason")

        if st.button("Add Grant", type="primary", use_container_width=True):
            if child and parent and child != parent:
                import uuid
                grant_id = f"GRANT_{uuid.uuid4().hex[:8].upper()}"
                if self.repo.save_standardized_grant(grant_id, layer, child, parent, description, True, reason):
                    st.success(f"✅ Added grant: {child} → {parent}")
                    st.rerun()
                else:
                    st.error("Failed to add grant")
            else:
                st.error("Child and Parent roles must be different and non-empty")

    def _display_grants_table(self, grants: list, layer: str) -> None:
        """Display grants in a table with edit/delete options"""
        if not grants:
            st.caption("—")
            return

        for grant in grants:
            grant_id = grant.get('GRANT_ID') or grant.get('grant_id')
            child = grant.get('CHILD_LEVEL') or grant.get('child_level')
            parent = grant.get('PARENT_LEVEL') or grant.get('parent_level')
            description = grant.get('DESCRIPTION') or grant.get('description') or ""
            is_active = grant.get('IS_ACTIVE') or grant.get('is_active')

            col1, col2, col3, col4 = st.columns([1.5, 2, 1.5, 1])
            with col1:
                st.caption(f"**{child}** → **{parent}**")
            with col2:
                st.caption(description)
            with col3:
                status = "🟢 Active" if is_active else "🔴 Inactive"
                st.caption(status)
            with col4:
                if st.button("🗑️", key=f"del_grant_{grant_id}", help=f"Delete {child} → {parent}"):
                    if self.repo.delete_standardized_grant(grant_id, "User deleted via UI"):
                        st.success(f"Deleted grant")
                        st.rerun()
                    else:
                        st.error(f"Failed to delete grant")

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

        st.dataframe(audit_data, use_container_width=True)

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
                if st.button("Cancel", use_container_width=True):
                    st.rerun()
            with col2:
                if st.button("✓ Deploy", type="primary", use_container_width=True):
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
                if st.button("Cancel", use_container_width=True):
                    st.rerun()
            with col2:
                if st.button("✓ Standardize", type="primary", use_container_width=True):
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
            - ✅ Database will be removed from governance tracking
            - ✅ Database name removed from control table
            - ❌ Standardized roles **WILL NOT be deleted** (they stay in Snowflake)
            - ❌ Privileges **WILL NOT be revoked** (they stay in effect)
            - ❌ No data is affected

            The roles and permissions remain active in Snowflake. You can re-onboard this database later.
            """)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Cancel", use_container_width=True):
                    st.rerun()
            with col2:
                if st.button("✓ Confirm Offboard", type="primary", use_container_width=True):
                    if self.repo.update_managed_database(db_name, False):
                        st.success(f"Offboarded {db_name}")
                        st.rerun()
                    else:
                        st.error(f"Failed to offboard {db_name}")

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

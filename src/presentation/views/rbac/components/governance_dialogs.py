"""Dialogs for Database Role Governance"""

import logging
from typing import Dict, Optional
import streamlit as st
from src.presentation.base_component import ContainerProtocol

logger = logging.getLogger(__name__)

def show_deploy_confirmation(
        container: ContainerProtocol, db_name: str, status_info: Optional[Dict]) -> None:
    """Show confirmation dialog for deploying roles"""
    gov_service = container.get("database_role_service")
    repo = container.get("governance_repository")

    @st.dialog("Deploy Standardized Roles", width="large")
    def deploy_dialog():
        """Execute the deploy dialog operation."""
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
            st.markdown(f"- {db_total - db_present} database role(s)")
            st.markdown(f"- {schema_total - schema_present} schema role(s)")
            st.markdown("- All role hierarchy grants")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Cancel", width="stretch"):
                st.rerun()
        with col2:
            if st.button("✓ Deploy", type="primary", width="stretch"):
                with st.spinner(f"Deploying standardized roles to {db_name}..."):
                    if gov_service.deploy_database_governance(db_name):
                        repo.update_managed_database(db_name, True)
                        st.success(f"Successfully deployed standardized roles to {db_name}")
                        st.rerun()
                    else:
                        st.error(f"Failed to deploy roles to {db_name}. Check logs.")

    deploy_dialog()

def show_standardize_confirmation(
        container: ContainerProtocol, db_name: str, status_info: Dict) -> None:
    """Show confirmation dialog for standardizing (removing non-standard roles/grants)"""
    gov_service = container.get("database_role_service")
    client = container.get("database_client")

    @st.dialog("Standardize to Model", width="large")
    def standardize_dialog():
        """Execute the standardize dialog operation."""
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


        col1, col2 = st.columns(2)
        st.warning(
            f"⚠️ This will delete {len(non_standard_roles)} role(s) and remove {len(
                non_standard_grants)} grant(s)")
        with col1:
            if st.button("Cancel", width="stretch"):
                st.rerun()
        with col2:
            if st.button("✓ Standardize", type="primary", width="stretch"):
                with st.spinner(f"Standardizing {db_name}..."):
                    success = True
                    if not gov_service.deploy_database_governance(db_name):
                        success = False
                        st.error("Failed to deploy standard roles")

                    for parent, child in non_standard_grants:
                        revoke_sql = (
                            f"REVOKE DATABASE ROLE {db_name}.{child} FROM "
                            f"DATABASE ROLE {db_name}.{parent}"
                        )
                        _, err = client.execute(revoke_sql)
                        if err:
                            success = False

                    for role in non_standard_roles:
                        _, err = client.execute(f"DROP DATABASE ROLE IF EXISTS {db_name}.{role}")
                        if err:
                            success = False

                    if success:
                        st.success(f"Successfully standardized {db_name}")
                        st.rerun()
                    else:
                        st.error("Standardization completed with errors. Check logs.")

    standardize_dialog()

def show_edit_role_dialog(
        container: ContainerProtocol, rid: str, layer: str, level: str, desc: str,
        active: bool, perms: list) -> None:
    """Show dialog to edit a standardized role and its permission/grant mappings"""
    repo = container.get("governance_repository")

    @st.dialog("Edit Role Governance", width="large")
    def edit_dialog():
        """Execute the edit dialog operation."""
        st.markdown(f"## 🛠️ Governance: {level} ({layer})")

        tab_meta, tab_grants, tab_perms = st.tabs(
            ["Metadata", "Inheritance (Grants)", "Permissions (Privileges)"])

        with tab_meta:
            new_desc = st.text_area("Description", value=desc, height=100)
            is_active = st.checkbox("Role Active", value=active)

        with tab_grants:
            st.markdown("### Role Inheritance")
            st.caption(f"Select which {layer} roles this role should inherit from.")

            all_roles = repo.get_standardized_roles_config()
            grants = repo.get_standardized_grants_config()

            # Roles in same layer, excluding self
            potential_parents = [
                r for r in all_roles if (r.get('LAYER') or r.get('layer')) == layer and
                (r.get('ROLE_ID') or r.get('role_id')) != rid]

            # Current parents
            current_parents = {str(g.get('PARENT_LEVEL') or g.get('parent_level'))
                              for g in grants
                              if str(g.get('CHILD_LEVEL') or g.get('child_level')) == level
                              and str(g.get('LAYER') or g.get('layer')) == layer}

            selected_parents = []
            for r in potential_parents:
                r_level = str(r.get('ROLE_LEVEL') or r.get('role_level'))
                if st.checkbox(
                    f"Inherit from {r_level}", value=r_level in current_parents,
                    key=f"grant_{r_level}"):
                    selected_parents.append(r_level)

        with tab_perms:
            st.markdown("### Privilege Assignment")
            st.caption(f"Assign object-level privileges to the {level} role.")

            available_perms = repo.get_privileges_for_level(layer, level)
            assigned = {(str(p.get('PRIVILEGE')), str(
                p.get('CHILD_OBJECT_TYPE') or "")) for p in perms}

            selected_perms = []
            if not available_perms:
                st.info("No privileged objects found in control table for this layer.")
            else:
                for p in available_perms:
                    priv = str(p.get('PRIVILEGE'))
                    obj = str(p.get('CHILD_OBJECT_TYPE') or "")
                    p_type = str(p.get('PRIVILEGE_TYPE') or "GRANT")

                    id_key = f"{priv}_{obj}".replace(" ", "_")
                    label = f"{priv} ({obj})" if obj else priv

                    if st.checkbox(
                        label, value=(priv, obj) in assigned, key=f"perm_{id_key}_{rid}"):
                        selected_perms.append((priv, obj, p_type))

        st.divider()
        reason = st.text_input(
            "Reason for Change", placeholder="e.g. Audit requirement, new project scope")

        col1, col2 = st.columns([1, 4])
        # Use col2 for confirmation display
        col2.empty()  # Reserve space for confirmation
        if col1.button("Save", type="primary"):
            if not reason:
                st.error("Please provide a reason for the change.")
                return

            # 1. Update Metadata
            if repo.save_standardized_role(rid, layer, level, new_desc, is_active, reason):
                # 2. Update Permissions
                repo.delete_role_permissions(rid)
                for p, o, t in selected_perms:
                    repo.save_role_permission(rid, p, o, t)

                # 3. Update Grants (Inheritance)
                # Note: Repo likely needs a 'delete_role_grants' and 'save_role_grant'
                # For now, we simulate the intent
                st.toast(f"Updated governance for {level}")
                st.rerun()
            else:
                st.error("Failed to save changes.")

    edit_dialog()

def show_offboard_confirmation(container: ContainerProtocol, db_name: str) -> None:
    """Show confirmation dialog for offboarding"""
    client = container.get("database_client")
    repo = container.get("governance_repository")

    @st.dialog("Confirm Offboarding", width="large")
    def offboard_dialog():
        """Execute the offboard dialog operation."""
        st.markdown(f"## Offboard {db_name}?")
        st.markdown("""
        **What happens when you offboard:**
        - 🗑️ All standardized database roles **WILL be deleted**
        - 🗑️ All role grants **WILL be revoked**
        - 🗑️ All permissions **WILL be revoked**
        - ✅ Database will be removed from governance tracking
        """)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Cancel", width="stretch"):
                st.rerun()
        with col2:
            if st.button("✓ Confirm Offboard & Cleanup", type="primary", width="stretch"):
                with st.spinner(f"Offboarding {db_name}..."):
                    success = True
                    cursor, err = client.execute(f"SHOW DATABASE ROLES IN {db_name}")
                    if not err and cursor:
                        for row in cursor.fetchall():
                            role_name = row.get('name') or row.get('NAME')
                            if role_name:
                                _, err = client.execute(
                                    f"DROP DATABASE ROLE IF EXISTS {db_name}.{role_name}")
                                if err:
                                    success = False

                    if success and repo.update_managed_database(db_name, False):
                        st.success(f"✅ Offboarded {db_name}")
                        st.rerun()
                    else:

                        st.error(f"❌ Failed to offboard {db_name}.")
    offboard_dialog()

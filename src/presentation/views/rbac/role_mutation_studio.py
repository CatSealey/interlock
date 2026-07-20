"""Role Mutation Studio tab component"""

import logging
from typing import Any, List

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.rbac.shared import PROTECTED_ROLES

logger = logging.getLogger(__name__)


class RoleMutationStudioTab(StreamlitComponent):
    """Component for modifying existing role permissions and properties"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Role Mutation Studio tab"""
        st.markdown("#### Modify Existing Role Permissions")

        col1, col2 = st.columns(2)

        with col1:
            self._render_role_details()

        with col2:
            self._render_role_modification()

    def _render_role_details(self) -> None:
        """Render role details panel"""
        st.markdown("#### Select Role to Edit")

        try:
            rbac_service = self.container.get("rbac_service")
            all_roles_result = rbac_service.get_all_roles()
            all_roles = all_roles_result.value if all_roles_result.is_success() else []
            role_names = [r.role_name for r in all_roles] if all_roles else []

            if role_names:
                selected_role = st.selectbox("Role to Inspect", options=role_names, key="role_details_select")

                if selected_role:
                    role_result = rbac_service.get_role(selected_role)
                    role = role_result.value if role_result.is_success() else None
                    if role:
                        st.info("📋 Role Details:")
                        role_details: dict[str, Any] = {
                            "Role Name": role.role_name,
                            "Scope": role.role_scope,
                            "Parent Role": role.parent_role_name or "None",
                            "Bespoke": role.is_bespoke,
                            "Owner": role.business_owner or "N/A",
                            "Enabled": role.is_enabled,
                        }
                        st.json(role_details)
                        st.session_state["inspected_role"] = selected_role
            else:
                st.info("No roles created yet")

        except Exception as e:
            st.warning(f"Could not load roles: {str(e)}")
            logger.exception("Role details loading error")

    def _render_role_modification(self) -> None:
        """Render role modification panel"""
        st.markdown("#### Modify Role")

        try:
            rbac_service = self.container.get("rbac_service")
            all_roles_result = rbac_service.get_all_roles()
            all_roles = all_roles_result.value if all_roles_result.is_success() else []
            role_names = [r.role_name for r in all_roles] if all_roles else []

            if role_names:
                selected_role = st.selectbox("Role to Modify", options=role_names, key="role_modify_select")

                if selected_role and selected_role not in PROTECTED_ROLES:
                    action = st.radio("Action", options=["Change Parent", "Update Business Owner"], key="modify_action_radio")

                    if action == "Change Parent":
                        self._render_change_parent(selected_role, role_names, rbac_service)
                    elif action == "Update Business Owner":
                        self._render_update_owner(selected_role, rbac_service)

                elif selected_role and selected_role in PROTECTED_ROLES:
                    st.error(f"🛑 Cannot modify protected role: {selected_role}")
            else:
                st.info("No roles created yet")

        except Exception as e:
            st.warning(f"Could not load roles: {str(e)}")
            logger.exception("Role modification loading error")

    def _render_change_parent(self, selected_role: str, role_names: List[str], rbac_service: Any) -> None:
        """Render change parent role UI"""
        parent_options = ["None (root role)"] + [r for r in role_names if r != selected_role]
        new_parent = st.selectbox("New Parent Role", options=parent_options, key="new_parent_select")

        if st.button("✅ Update Parent", key="update_parent_btn"):
            self._execute_update_parent(selected_role, new_parent, rbac_service)

    def _execute_update_parent(self, selected_role: str, new_parent: str, rbac_service: Any) -> None:
        """Execute parent role update"""
        try:
            parent_value = None if new_parent == "None (root role)" else new_parent
            result = rbac_service.update_role_parent(selected_role, parent_value)

            if result.success:
                st.success(f"✅ Parent role updated for {selected_role}")
                st.rerun()
            else:
                st.error(f"❌ Error: {', '.join(result.errors)}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.exception("Parent role update error")

    def _render_update_owner(self, selected_role: str, rbac_service: Any) -> None:
        """Render update business owner UI"""
        new_owner = st.text_input("New Business Owner Email", placeholder="owner@company.com", key="new_owner_input")

        if st.button("✅ Update Owner", key="update_owner_btn"):
            self._execute_update_owner(selected_role, new_owner, rbac_service)

    def _execute_update_owner(self, selected_role: str, new_owner: str, rbac_service: Any) -> None:
        """Execute business owner update"""
        try:
            if not new_owner:
                st.error("❌ Business owner email is required")
                return

            result = rbac_service.update_role_owner(selected_role, new_owner)

            if result.success:
                st.success(f"✅ Business owner updated for {selected_role}")
                st.rerun()
            else:
                st.error(f"❌ Error: {', '.join(result.errors)}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.exception("Owner update error")

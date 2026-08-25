"""Role Mutation Modifier component for changing roles"""


from typing import List
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.domain.core.exceptions import AppError

class MutationModifier(RBACComponent):
    """Component for role modification in the Role Management tab"""

    def render(self, role_names: List[str]) -> None:
        """Render role modification panel"""
        st.markdown("#### Modify Role")

        selected_mutation_role = st.session_state.get("selected_mutation_role")
        index = 0
        if isinstance(selected_mutation_role, str) and selected_mutation_role in role_names:
            index = role_names.index(selected_mutation_role)

        selected_role = st.selectbox(
            "Role to Modify",
            options=role_names,
            key="role_modify_select",
            index=index
        )

        if not selected_role:
            return

        if self.check_protected_role(selected_role):
            return

        action = st.radio("Action", options=[
            "Change Parent", "Update Business Owner"], key="modify_action_radio")

        if action == "Change Parent":
            self._render_change_parent(selected_role, role_names)
        elif action == "Update Business Owner":
            self._render_update_owner(selected_role)

    def _render_change_parent(self, selected_role: str, role_names: List[str]) -> None:
        """Render change parent role UI"""
        parent_options = ["None (root role)"] + [r for r in role_names if r != selected_role]

        role = self.get_role_details(selected_role)
        current_parent = role.parent_role_name if role else None

        default_idx = 0
        if current_parent in parent_options:
            default_idx = parent_options.index(current_parent)

        new_parent = st.selectbox(
            "New Parent Role", options=parent_options, index=default_idx, key="new_parent_select")

        if st.button("✅ Update Parent", key="update_parent_btn", width="stretch"):
            self._execute_update_parent(selected_role, new_parent)

    def _execute_update_parent(self, selected_role: str, new_parent: str) -> None:
        """Execute parent role update"""
        try:
            parent_value = None if new_parent == "None (root role)" else new_parent
            result = self.rbac_service.update_role_parent(selected_role, parent_value)

            if self.handle_result(result, success_msg="Parent role updated successfully"):
                st.rerun()
        except AppError as e:

            st.error(f"❌ Execution failed: {str(e)}")
    def _render_update_owner(self, selected_role: str) -> None:
        """Render update business owner UI"""
        role = self.get_role_details(selected_role)
        current_owner = role.business_owner if role else ""

        new_owner = st.text_input(
            "New Business Owner Email", value=current_owner or "",
            placeholder="owner@company.com", key="new_owner_input")

        if st.button("✅ Update Owner", key="update_owner_btn", width="stretch"):
            self._execute_update_owner(selected_role, new_owner)

    def _execute_update_owner(self, selected_role: str, new_owner: str) -> None:
        """Execute business owner update"""
        try:
            if not new_owner:
                st.error("❌ Business owner email is required")
                return

            result = self.rbac_service.update_role_owner(selected_role, new_owner)

            if self.handle_result(result, success_msg="Business owner updated successfully"):
                st.rerun()
        except AppError as e:
            st.error(f"❌ Execution failed: {str(e)}")

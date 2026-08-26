"""Role Mutation Details component for inspecting roles"""

from typing import Any, List
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent

class MutationDetails(RBACComponent):
    """Component for role inspection in the Role Management tab"""

    def render(self, role_names: List[str]) -> None:
        """Render role details panel"""
        st.markdown("#### Select Role to Inspect")

        selected_mutation_role = st.session_state.get("selected_mutation_role")
        index = 0
        if isinstance(selected_mutation_role, str) and selected_mutation_role in role_names:
            index = role_names.index(selected_mutation_role)

        selected_role = st.selectbox(
            "Role to Inspect",
            options=role_names,
            key="role_details_select",
            index=index
        )

        if selected_role:
            role = self.get_role_details(selected_role)
            if role:
                st.info("📋 Role Details:")
                role_details_dict: dict[str, Any] = {
                    "Role Name": role.role_name,
                    "Scope": role.role_scope,
                    "Parent Role": role.parent_role_name or "None",
                    "Bespoke": role.is_bespoke,
                    "Owner": role.business_owner or "N/A",
                    "Enabled": role.is_enabled,
                }
                st.json(role_details_dict)
                st.session_state["inspected_role"] = selected_role

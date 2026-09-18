"""Role Lifecycle Preview component for reviewing and creating roles"""

from typing import Any, Dict
import streamlit as st
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.presentation.views.rbac.base import RBACComponent
from src.domain.core.exceptions import AppError

class LifecyclePreview(RBACComponent):
    """Component for role preview and creation trigger"""

    SCOPE_MAP = {
        "ACCOUNT_ROLE": "ACCOUNT",
        "DATABASE_ROLE": "DATABASE",
        "SCHEMA_ROLE": "SCHEMA"
    }

    def render(self, wizard_data: Dict[str, Any]) -> None:
        """Render role preview and creation button"""
        st.markdown("#### Preview & Create")

        role_name_prefix = wizard_data.get("prefix", "")
        role_suffix = wizard_data.get("suffix", "")
        parent_role = wizard_data.get("parent")

        if role_name_prefix:
            generated_role_name = self.rbac_service.generate_role_name(
                role_name_prefix, role_suffix)

            st.info(f"📝 Generated Role Name: `{generated_role_name}`")

            if parent_role:
                st.code(f"GRANT ROLE {generated_role_name} TO ROLE {parent_role};", language="sql")

            if st.button("✅ Create Role", key="create_role_btn"):
                self._execute_create_role(wizard_data, generated_role_name)

    def _execute_create_role(self, wizard_data: Dict[str, Any], generated_role_name: str) -> None:
        """Execute role creation"""
        try:
            role_dto = RoleDefinitionDTO(
                role_name=generated_role_name,
                role_scope=self.SCOPE_MAP.get(wizard_data.get("scope", "ACCOUNT_ROLE"), "ACCOUNT"),
                database_name=wizard_data.get(
                    "db_name") if wizard_data.get(
                        "scope") in ["DATABASE_ROLE", "SCHEMA_ROLE"] else None,
                schema_name=wizard_data.get(
                    "schema_name") if wizard_data.get("scope") == "SCHEMA_ROLE" else None,
                parent_role_name=wizard_data.get("parent"),
                is_bespoke=wizard_data.get("is_bespoke", False),
                business_owner=wizard_data.get("owner") if wizard_data.get("is_bespoke") else None,
            )

            result = self.rbac_service.create_role(role_dto)

            # handle_result is likely in RBACComponent or StreamlitComponent
            if self.handle_result(
                result, success_msg=f"Role `{generated_role_name}` created successfully"):
                st.rerun()

        except AppError as e:
            st.error(f"❌ Error creating role: {str(e)}")

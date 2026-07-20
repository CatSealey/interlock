"""Lifecycle Provisioning tab component"""

import logging
from typing import Dict, Any, Optional

import streamlit as st

from src.domain.rbac.contracts import RoleDefinitionDTO
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.rbac.shared import ROLE_SUFFIXES

logger = logging.getLogger(__name__)


class LifecycleProvisioningTab(StreamlitComponent):
    """Component for unified lifecycle provisioning of roles with enforced naming rules"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self._scope_map = {"ACCOUNT_ROLE": "ACCOUNT", "DATABASE_ROLE": "DATABASE", "SCHEMA_ROLE": "SCHEMA"}

    def render(self) -> None:
        """Render the Lifecycle Provisioning tab"""
        st.markdown("#### Create & Manage Roles with Enforced Naming Rules")

        col1, col2 = st.columns(2)

        with col1:
            self._render_role_wizard()

        with col2:
            self._render_preview_and_create()

    def _render_role_wizard(self) -> None:
        """Render the role definition wizard form"""
        st.markdown("#### Role Definition Wizard")

        role_name_prefix = st.text_input(
            "Role Name Prefix (e.g., ANALYTICS, FINANCE)",
            placeholder="ANALYTICS",
            help="Organization or department prefix",
            key="role_prefix_input",
        )

        role_suffix = st.selectbox(
            "Role Suffix (Access Level)",
            options=list(ROLE_SUFFIXES.keys()),
            format_func=lambda x: f"{x} - {ROLE_SUFFIXES[x]}",
            key="role_suffix_select",
        )

        role_scope = st.radio("Role Scope", options=["ACCOUNT_ROLE", "DATABASE_ROLE", "SCHEMA_ROLE"], key="role_scope_radio")

        database_name: Optional[str] = None
        schema_name: Optional[str] = None
        if role_scope in ["DATABASE_ROLE", "SCHEMA_ROLE"]:
            database_name = st.text_input("Database Name", placeholder="ANALYTICS_DB", key="db_name_input")
            if role_scope == "SCHEMA_ROLE":
                schema_name = st.text_input("Schema Name", placeholder="BRONZE", key="schema_name_input")

        is_bespoke = st.checkbox("🚨 Bespoke Exception (requires additional fields)", key="is_bespoke_check")

        business_owner: Optional[str] = None
        review_freq = 90
        if is_bespoke:
            business_owner = st.text_input("Business Owner Email", placeholder="owner@company.com", key="owner_email_input")
            review_freq = st.number_input("Review Frequency (days)", value=90, min_value=30, max_value=365, key="review_freq_input")

        parent_role = self._get_parent_role_selection()

        st.session_state["role_wizard"] = {
            "prefix": role_name_prefix,
            "suffix": role_suffix,
            "scope": role_scope,
            "db_name": database_name,
            "schema_name": schema_name,
            "is_bespoke": is_bespoke,
            "owner": business_owner,
            "review_freq": review_freq,
            "parent": parent_role,
        }

    def _get_parent_role_selection(self) -> Optional[str]:
        """Get parent role selection with fallback"""
        try:
            rbac_service = self.container.get("rbac_service")
            available_roles_result = rbac_service.get_all_roles()
            available_roles = available_roles_result.value if available_roles_result.is_success() else []
            role_names = [r.role_name for r in available_roles] if available_roles else []

            parent_role = st.selectbox(
                "Parent Role (for inheritance)",
                options=[""] + role_names,
                format_func=lambda x: x if x else "None (root role)",
                key="parent_role_select",
            )
            return parent_role if parent_role else None
        except Exception:
            parent_role = st.text_input(
                "Parent Role (for inheritance)",
                placeholder="PARENT_ROLE (optional)",
                help="Leave empty for root roles",
                key="parent_role_input",
            )
            return parent_role if parent_role else None

    def _render_preview_and_create(self) -> None:
        """Render role preview and creation button"""
        st.markdown("#### Preview & Create")

        wizard_data = st.session_state.get("role_wizard", {})
        role_name_prefix = wizard_data.get("prefix", "")
        role_suffix = wizard_data.get("suffix", "")
        parent_role = wizard_data.get("parent")

        if role_name_prefix:
            prefix = role_name_prefix.upper().strip()
            suffix = role_suffix.strip()
            if suffix.startswith("_"):
                suffix = suffix[1:]
            generated_role_name = f"{prefix}__{suffix}"
            st.info(f"📝 Generated Role Name: `{generated_role_name}`")

            if parent_role:
                st.code(f"GRANT ROLE {generated_role_name} TO ROLE {parent_role};", language="sql")

            if st.button("✅ Create Role", key="create_role_btn"):
                self._execute_create_role(wizard_data, generated_role_name)

    def _execute_create_role(self, wizard_data: Dict[str, Any], generated_role_name: str) -> None:
        """Execute role creation"""
        try:
            rbac_service = self.container.get("rbac_service")

            role_dto = RoleDefinitionDTO(
                role_name=generated_role_name,
                role_scope=self._scope_map.get(wizard_data.get("scope", "ACCOUNT_ROLE"), "ACCOUNT"),
                database_name=wizard_data.get("db_name") if wizard_data.get("scope") in ["DATABASE_ROLE", "SCHEMA_ROLE"] else None,
                schema_name=wizard_data.get("schema_name") if wizard_data.get("scope") == "SCHEMA_ROLE" else None,
                parent_role_name=wizard_data.get("parent"),
                is_bespoke=wizard_data.get("is_bespoke", False),
                business_owner=wizard_data.get("owner") if wizard_data.get("is_bespoke") else None,
            )

            result = rbac_service.create_role(role_dto)

            if result.success:
                st.success(f"✅ Role `{generated_role_name}` created successfully")
                st.rerun()
            else:
                st.error(f"❌ Error creating role: {', '.join(result.errors)}")

        except Exception as e:
            st.error(f"❌ Error creating role: {str(e)}")
            logger.exception("Role creation error")

"""Role creation and editing form components"""

from typing import Optional
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.rbac import RoleDefinitionDTO
from src.domain.rbac.models import RoleScope, RoleType


class RoleCreatorForm(BaseForm):
    """Reusable form for creating new roles"""

    def __init__(self, available_roles: list = None, key_prefix: str = "role_creator"):
        super().__init__(key_prefix)
        self.available_roles = available_roles or []

    def _render_fields(self) -> Optional[RoleDefinitionDTO]:
        """Render form fields for role creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Role Details")

            role_name = st.text_input(
                "Role Name",
                placeholder="DATA__ANALYST",
                help="Format: PREFIX__TYPE (e.g., ANALYTICS__ANALYST)",
                key=self._get_key("name"),
            )

            role_scope = st.selectbox(
                "Role Scope",
                options=[e.value for e in RoleScope],
                key=self._get_key("scope"),
            )

            role_type = st.selectbox(
                "Role Type",
                options=[e.value for e in RoleType],
                key=self._get_key("type"),
            )

        with col2:
            st.subheader("Additional Details")

            access_level = st.text_input(
                "Access Level",
                placeholder="READER, WRITER, OWNER",
                key=self._get_key("access_level"),
            )

            is_bespoke = st.checkbox(
                "🚨 Bespoke Role (requires business owner)",
                key=self._get_key("bespoke"),
            )

            business_owner = None
            if is_bespoke:
                business_owner = st.text_input(
                    "Business Owner Email",
                    placeholder="owner@company.com",
                    key=self._get_key("owner"),
                )

        # Database/Schema fields if needed
        database_name = None
        schema_name = None

        if role_scope != "ACCOUNT":
            st.markdown("---")
            st.subheader("Scope Configuration")

            database_name = st.text_input(
                "Database Name",
                placeholder="ANALYTICS_DB",
                key=self._get_key("database"),
            )

            if role_scope == "SCHEMA":
                schema_name = st.text_input(
                    "Schema Name",
                    placeholder="SILVER",
                    key=self._get_key("schema"),
                )

        # Parent role selection
        st.markdown("---")
        parent_role_name = st.selectbox(
            "Parent Role (optional)",
            options=["None"] + self.available_roles,
            key=self._get_key("parent"),
        )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Create Role", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return RoleDefinitionDTO(
                role_name=role_name,
                role_scope=role_scope,
                access_level=access_level if access_level else None,
                database_name=database_name,
                schema_name=schema_name,
                parent_role_name=parent_role_name if parent_role_name != "None" else None,
                is_bespoke=is_bespoke,
                business_owner=business_owner,
            )

        return None

    def render(self) -> Optional[RoleDefinitionDTO]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class RoleBindingForm(BaseForm):
    """Form for assigning roles to users/roles"""

    def __init__(self, available_roles: list = None, key_prefix: str = "role_binding"):
        super().__init__(key_prefix)
        self.available_roles = available_roles or []

    def _render_fields(self) -> Optional[tuple]:
        """Render form fields for role binding"""
        st.subheader("Grant Role to User/Role")

        col1, col2 = st.columns(2)

        with col1:
            grantee_type = st.radio(
                "Grantee Type",
                options=["USER", "ROLE"],
                key=self._get_key("grantee_type"),
            )

            grantee_name = st.text_input(
                f"{grantee_type} Name",
                placeholder="john@company.com" if grantee_type == "USER" else "PARENT_ROLE",
                key=self._get_key("grantee_name"),
            )

        with col2:
            role_to_assign = st.selectbox(
                "Role to Assign",
                options=self.available_roles,
                key=self._get_key("role"),
            )

            binding_reason = st.text_area(
                "Reason for Assignment",
                placeholder="Why is this role needed?",
                height=100,
                key=self._get_key("reason"),
            )

        is_exception = st.checkbox(
            "🚨 Exception Binding (requires approval)",
            key=self._get_key("exception"),
        )

        approved_by = None
        if is_exception:
            approved_by = st.text_input(
                "Approved By",
                placeholder="approver@company.com",
                key=self._get_key("approved_by"),
            )

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Grant Role", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "grantee_type": grantee_type,
                "grantee_name": grantee_name,
                "role_name": role_to_assign,
                "binding_reason": binding_reason,
                "is_exception": is_exception,
                "approved_by": approved_by,
            }

        return None

    def render(self) -> Optional[tuple]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")

"""RBAC roles form components (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Any, Optional, List
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.rbac.roles.renderers import (
    FormRenderer,
    RoleCreatorFormRenderer,
    RoleBindingFormRenderer,
)
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO


class RoleCreatorForm(BaseComponent):
    """Form for creating RBAC roles - dependency injection pattern."""

    def __init__(
        self,
        available_roles: Optional[List[str]] = None,
        key_prefix: str = "role_creator",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.available_roles = available_roles or []
        self.renderer = renderer or RoleCreatorFormRenderer()

    def render(self) -> Optional[RoleDefinitionDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                role_name_key=self._get_key("name"),
                role_scope_key=self._get_key("scope"),
                role_type_key=self._get_key("type"),
                access_level_key=self._get_key("access_level"),
                is_bespoke_key=self._get_key("bespoke"),
                business_owner_key=self._get_key("owner"),
                database_name_key=self._get_key("database"),
                schema_name_key=self._get_key("schema"),
                parent_role_name_key=self._get_key("parent"),
                available_roles=self.available_roles,
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Role", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return RoleDefinitionDTO(
                    role_name=str(form_data["role_name"]) if form_data["role_name"] else "",
                    role_scope=str(form_data["role_scope"]) if form_data["role_scope"] else "",
                    access_level=str(form_data["access_level"]) if isinstance(form_data["access_level"], str) else None,
                    database_name=str(form_data["database_name"]) if isinstance(form_data["database_name"], str) else None,
                    schema_name=str(form_data["schema_name"]) if isinstance(form_data["schema_name"], str) else None,
                    parent_role_name=str(form_data["parent_role_name"]) if isinstance(form_data["parent_role_name"], str) and form_data["parent_role_name"] != "None" else None,
                    is_bespoke=bool(form_data["is_bespoke"]) if isinstance(form_data["is_bespoke"], bool) else False,
                    business_owner=str(form_data["business_owner"]) if isinstance(form_data["business_owner"], str) else None,
                )

        return None


class RoleBindingForm(BaseComponent):
    """Form for assigning RBAC roles - dependency injection pattern."""

    def __init__(
        self,
        available_roles: Optional[List[str]] = None,
        key_prefix: str = "role_binding",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.available_roles = available_roles or []
        self.renderer = renderer or RoleBindingFormRenderer()

    def render(self) -> Optional[RoleBindingDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                available_roles=self.available_roles,
                grantee_type_key=self._get_key("grantee_type"),
                grantee_name_key=self._get_key("grantee_name"),
                role_name_key=self._get_key("role"),
                binding_reason_key=self._get_key("reason"),
                is_exception_key=self._get_key("exception"),
                approved_by_key=self._get_key("approved_by"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Grant Role", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return RoleBindingDTO(
                    role_name=str(form_data["role_name"]) if form_data["role_name"] else "",
                    grantee_type=str(form_data["grantee_type"]) if form_data["grantee_type"] else "",
                    grantee_name=str(form_data["grantee_name"]) if form_data["grantee_name"] else "",
                    binding_reason=str(form_data["binding_reason"]) if isinstance(form_data["binding_reason"], str) else None,
                    is_exception=bool(form_data["is_exception"]) if isinstance(form_data["is_exception"], bool) else False,
                    approved_by=str(form_data["approved_by"]) if isinstance(form_data["approved_by"], str) else None,
                )

        return None

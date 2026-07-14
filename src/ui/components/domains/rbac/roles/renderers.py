"""RBAC roles rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union, Literal
import streamlit as st
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.width: Literal["stretch", "content"] = "stretch" if use_container_width else "content"

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width=self.width,
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Union[RoleDefinitionDTO, RoleBindingDTO]) -> None:
        """Render detail view for an item."""
        pass


class RoleDetailRenderer(DetailRenderer):
    """Render role definition detail views."""

    def render_detail(self, item: Union[RoleDefinitionDTO, RoleBindingDTO]) -> None:
        """Render role details."""
        if not isinstance(item, RoleDefinitionDTO):
            st.warning("Expected RoleDefinitionDTO for role detail view")
            return

        st.subheader(f"🏷️ {item.role_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Scope", item.role_scope)
        with col2:
            role_type = "🚨 Bespoke" if item.is_bespoke else "✅ Managed"
            st.metric("Type", role_type)
        with col3:
            st.metric("Status", "Active" if item.is_enabled else "Inactive")

        col1, col2 = st.columns(2)
        with col1:
            if item.business_owner:
                st.metric("Business Owner", item.business_owner)
        with col2:
            if item.access_level:
                st.metric("Access Level", item.access_level)

        if item.database_name:
            st.markdown(f"**Database:** {item.database_name}")
        if item.schema_name:
            st.markdown(f"**Schema:** {item.schema_name}")
        if item.parent_role_name:
            st.markdown(f"**Parent Role:** {item.parent_role_name}")


class RoleBindingDetailRenderer(DetailRenderer):
    """Render role binding detail views."""

    def render_detail(self, item: Union[RoleDefinitionDTO, RoleBindingDTO]) -> None:
        """Render role binding details."""
        if not isinstance(item, RoleBindingDTO):
            st.warning("Expected RoleBindingDTO for binding detail view")
            return

        st.subheader(f"📋 Binding: {item.role_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Grantee Type", item.grantee_type)
        with col2:
            st.metric("Grantee Name", item.grantee_name)
        with col3:
            status_text = "🚨 Exception" if item.is_exception else "✅ Standard"
            st.metric("Type", status_text)

        if item.binding_reason:
            st.markdown(f"**Reason:** {item.binding_reason}")

        if item.is_exception and item.approved_by:
            st.markdown(f"**Approved By:** {item.approved_by}")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render form and return submitted data."""
        pass


class RoleCreatorFormRenderer(FormRenderer):
    """Render role creator form."""

    def render_form(self, available_roles: Optional[List[str]] = None, **kwargs) -> Optional[Dict[str, Any]]:
        """Render role creation form fields."""
        available_roles = available_roles or []

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Role Details")

            role_name = st.text_input(
                "Role Name",
                placeholder="DATA__ANALYST",
                help="Format: PREFIX__TYPE (e.g., ANALYTICS__ANALYST)",
                key=kwargs.get("role_name_key", "role_name"),
            )

            role_scope = st.selectbox(
                "Role Scope",
                options=["ACCOUNT", "DATABASE", "SCHEMA"],
                key=kwargs.get("role_scope_key", "role_scope"),
            )

            # Role Type placeholder - future enhancement
            st.selectbox(
                "Role Type (placeholder)",
                options=["STANDARD", "BESPOKE"],
                key=kwargs.get("role_type_key", "role_type"),
                disabled=True,
            )

        with col2:
            st.subheader("Additional Details")

            access_level = st.text_input(
                "Access Level",
                placeholder="READER, WRITER, OWNER",
                key=kwargs.get("access_level_key", "access_level"),
            )

            is_bespoke = st.checkbox(
                "🚨 Bespoke Role (requires business owner)",
                key=kwargs.get("is_bespoke_key", "is_bespoke"),
            )

            business_owner = None
            if is_bespoke:
                business_owner = st.text_input(
                    "Business Owner Email",
                    placeholder="owner@company.com",
                    key=kwargs.get("business_owner_key", "business_owner"),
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
                key=kwargs.get("database_name_key", "database_name"),
            )

            if role_scope == "SCHEMA":
                schema_name = st.text_input(
                    "Schema Name",
                    placeholder="SILVER",
                    key=kwargs.get("schema_name_key", "schema_name"),
                )

        # Parent role selection
        st.markdown("---")
        parent_role_name = st.selectbox(
            "Parent Role (optional)",
            options=["None"] + available_roles,
            key=kwargs.get("parent_role_key", "parent_role"),
        )

        return {
            "role_name": role_name,
            "role_scope": role_scope,
            "access_level": access_level,
            "database_name": database_name,
            "schema_name": schema_name,
            "parent_role_name": parent_role_name,
            "is_bespoke": is_bespoke,
            "business_owner": business_owner,
        }


class RoleBindingFormRenderer(FormRenderer):
    """Render role binding form."""

    def render_form(self, available_roles: Optional[List[str]] = None, **kwargs) -> Optional[Dict[str, Any]]:
        """Render role binding form fields."""
        available_roles = available_roles or []

        st.subheader("Grant Role to User/Role")

        col1, col2 = st.columns(2)

        with col1:
            grantee_type = st.radio(
                "Grantee Type",
                options=["USER", "ROLE"],
                key=kwargs.get("grantee_type_key", "grantee_type"),
            )

            grantee_name = st.text_input(
                f"{grantee_type} Name",
                placeholder="john@company.com" if grantee_type == "USER" else "PARENT_ROLE",
                key=kwargs.get("grantee_name_key", "grantee_name"),
            )

        with col2:
            if not available_roles:
                st.warning("No roles available. Create roles first.")
                return None

            role_to_assign = st.selectbox(
                "Role to Assign",
                options=available_roles,
                key=kwargs.get("role_to_assign_key", "role_to_assign"),
            )

            binding_reason = st.text_area(
                "Reason for Assignment",
                placeholder="Why is this role needed?",
                height=100,
                key=kwargs.get("binding_reason_key", "binding_reason"),
            )

        is_exception = st.checkbox(
            "🚨 Exception Binding (requires approval)",
            key=kwargs.get("is_exception_key", "is_exception"),
        )

        approved_by = None
        if is_exception:
            approved_by = st.text_input(
                "Approved By",
                placeholder="approver@company.com",
                key=kwargs.get("approved_by_key", "approved_by"),
            )

        return {
            "grantee_type": grantee_type,
            "grantee_name": grantee_name,
            "role_to_assign": role_to_assign,
            "binding_reason": binding_reason,
            "is_exception": is_exception,
            "approved_by": approved_by,
        }

"""RLS rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Optional, Any, Dict, List, Union, Literal
import streamlit as st
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO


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


class FilteredTableRenderer(TableRenderer):
    """Render filtered tables for RLS policies."""

    def __init__(
        self,
        base_renderer: Optional[TableRenderer] = None,
        search_key: str = "search",
        filter_key: str = "filter",
    ) -> None:
        self.base_renderer = base_renderer or StreamlitTableRenderer()
        self.search_key = search_key
        self.filter_key = filter_key

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        self.base_renderer.render_table(data)


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Union[RLSPolicyDTO, RLSAssignmentDTO]) -> None:
        """Render detail view for an item."""
        pass


class RLSPolicyDetailRenderer(DetailRenderer):
    """Render RLS policy detail views."""

    def render_detail(self, item: Union[RLSPolicyDTO, RLSAssignmentDTO]) -> None:
        """Render RLS policy details."""
        if not isinstance(item, RLSPolicyDTO):
            st.warning("Expected RLSPolicyDTO for policy detail view")
            return

        st.subheader(f"🔒 {item.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Policy Type", item.policy_type)
        with col2:
            st.metric("Status", "Active" if item.is_enabled else "Inactive")
        with col3:
            st.metric("Table", item.table_name)

        col1, col2 = st.columns(2)
        with col1:
            if item.database_name:
                st.metric("Database", item.database_name)
        with col2:
            if item.schema_name:
                st.metric("Schema", item.schema_name)

        if item.description:
            st.markdown(f"**Description:** {item.description}")

        st.markdown("**SQL Expression:**")
        st.code(item.expression, language="sql")

        if item.columns_affected:
            st.markdown(f"**Affected Columns:** {', '.join(item.columns_affected)}")


class RLSAssignmentDetailRenderer(DetailRenderer):
    """Render RLS assignment detail views."""

    def render_detail(self, item: Union[RLSPolicyDTO, RLSAssignmentDTO]) -> None:
        """Render RLS assignment details."""
        if not isinstance(item, RLSAssignmentDTO):
            st.warning("Expected RLSAssignmentDTO for assignment detail view")
            return

        st.subheader(f"📋 Assignment: {item.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Grantee Type", item.grantee_type)
        with col2:
            st.metric("Grantee Name", item.grantee_name)
        with col3:
            status_text = "🚨 Exception" if item.is_exception else "✅ Standard"
            st.metric("Type", status_text)

        if item.assignment_reason:
            st.markdown(f"**Reason:** {item.assignment_reason}")

        if item.is_exception and item.approved_by:
            st.markdown(f"**Approved By:** {item.approved_by}")

        st.metric("Active", "Yes" if item.is_active else "No")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render form and return submitted data."""
        pass


class RLSPolicyFormRenderer(FormRenderer):
    """Render RLS policy creation form."""

    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render policy form fields."""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Policy Details")

            policy_name = st.text_input(
                "Policy Name",
                placeholder="MASK_EMAIL_POLICY",
                help="Unique name for this policy",
                key=kwargs.get("policy_name_key", "policy_name"),
            )

            table_name = st.text_input(
                "Table Name",
                placeholder="CUSTOMERS",
                help="Snowflake table this policy applies to",
                key=kwargs.get("table_name_key", "table_name"),
            )

            policy_type = st.selectbox(
                "Policy Type",
                options=["MASKING", "ROW_ACCESS"],
                help="MASKING: Hide sensitive data | ROW_ACCESS: Filter rows",
                key=kwargs.get("policy_type_key", "policy_type"),
            )

        with col2:
            st.subheader("Scope")

            database_name = st.text_input(
                "Database Name",
                placeholder="ANALYTICS",
                key=kwargs.get("database_name_key", "database_name"),
            )

            schema_name = st.text_input(
                "Schema Name",
                placeholder="PUBLIC",
                key=kwargs.get("schema_name_key", "schema_name"),
            )

            columns_input = st.text_input(
                "Affected Columns (comma-separated)",
                placeholder="EMAIL,PHONE",
                help="Only for masking policies",
                key=kwargs.get("columns_input_key", "columns_input"),
            )

        # Expression
        st.markdown("---")
        st.subheader("Policy Expression")

        expression = st.text_area(
            "SQL Expression",
            placeholder="CASE WHEN current_role() = 'ANALYST' THEN true ELSE false END",
            height=120,
            help="SQL condition that controls when policy applies",
            key=kwargs.get("expression_key", "expression"),
        )

        description = st.text_area(
            "Description",
            placeholder="Explain the purpose of this policy",
            height=80,
            key=kwargs.get("description_key", "description"),
        )

        return {
            "policy_name": policy_name,
            "table_name": table_name,
            "policy_type": policy_type,
            "database_name": database_name,
            "schema_name": schema_name,
            "columns_input": columns_input,
            "expression": expression,
            "description": description,
        }


class RLSAssignmentFormRenderer(FormRenderer):
    """Render RLS assignment form."""

    def render_form(self, available_policies: Optional[List[str]] = None, **kwargs) -> Optional[Dict[str, Any]]:
        """Render assignment form fields."""
        st.subheader("Assign Policy to User/Role")

        col1, col2 = st.columns(2)

        with col1:
            grantee_type = st.radio(
                "Grantee Type",
                options=["USER", "ROLE"],
                key=kwargs.get("grantee_type_key", "grantee_type"),
            )

            grantee_name = st.text_input(
                f"{grantee_type} Name",
                placeholder="john@company.com" if grantee_type == "USER" else "ANALYST_ROLE",
                key=kwargs.get("grantee_name_key", "grantee_name"),
            )

        with col2:
            if not available_policies:
                st.warning("No policies available. Create policies first.")
                return None

            policy_name = st.selectbox(
                "Policy to Assign",
                options=available_policies,
                key=kwargs.get("policy_name_key", "policy_name"),
            )

            assignment_reason = st.text_area(
                "Reason for Assignment",
                placeholder="Why does this user/role need this policy?",
                height=80,
                key=kwargs.get("reason_key", "reason"),
            )

        is_exception = st.checkbox(
            "🚨 Exception Assignment (requires approval)",
            key=kwargs.get("exception_key", "exception"),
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
            "policy_name": policy_name,
            "assignment_reason": assignment_reason,
            "is_exception": is_exception,
            "approved_by": approved_by,
        }

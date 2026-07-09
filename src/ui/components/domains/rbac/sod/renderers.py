"""SoD rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Optional, Any, Dict, List, Union, Literal
import streamlit as st
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO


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
    """Render filtered tables for SoD constraints."""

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
    def render_detail(self, item: Union[SoDConstraintDTO, SoDViolationDTO]) -> None:
        """Render detail view for an item."""
        pass


class SoDConstraintDetailRenderer(DetailRenderer):
    """Render SoD constraint detail views."""

    def render_detail(self, item: Union[SoDConstraintDTO, SoDViolationDTO]) -> None:
        """Render SoD constraint details."""
        if not isinstance(item, SoDConstraintDTO):
            st.warning("Expected SoDConstraintDTO for constraint detail view")
            return

        st.subheader(f"🎯 {item.constraint_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Type", item.constraint_type)
        with col2:
            st.metric("Status", "Active" if item.is_enabled else "Inactive")
        with col3:
            st.metric("Severity", item.severity)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Role/Function A", item.role_or_function_a)
        with col2:
            st.metric("Role/Function B", item.role_or_function_b)

        if item.enforced_on:
            st.markdown(f"**Enforced On:** {item.enforced_on}")

        if item.description:
            st.markdown(f"**Description:** {item.description}")


class SoDViolationDetailRenderer(DetailRenderer):
    """Render SoD violation detail views."""

    def render_detail(self, item: Union[SoDConstraintDTO, SoDViolationDTO]) -> None:
        """Render SoD violation details."""
        if not isinstance(item, SoDViolationDTO):
            st.warning("Expected SoDViolationDTO for violation detail view")
            return

        st.subheader(f"⚠️ Violation: {item.violation_id}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Constraint", item.constraint_name)
        with col2:
            st.metric("User/Role", item.user_or_role)
        with col3:
            status_text = "🔴 Unresolved" if not item.is_resolved else "✅ Resolved"
            st.metric("Status", status_text)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Violation Type", item.violation_type)
        with col2:
            st.metric("Severity", item.severity)

        st.markdown(f"**Roles Involved:** {item.role_a} ↔ {item.role_b}")

        if item.is_resolved and item.resolution_notes:
            st.markdown(f"**Resolution Notes:** {item.resolution_notes}")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render form and return submitted data."""
        pass


class SoDConstraintFormRenderer(FormRenderer):
    """Render SoD constraint creation form."""

    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render constraint form fields."""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Constraint Details")

            constraint_name = st.text_input(
                "Constraint Name",
                placeholder="TREASURER_NOT_PAYMENT_APPROVER",
                help="Unique name for this constraint",
                key=kwargs.get("constraint_name_key", "constraint_name"),
            )

            constraint_type = st.selectbox(
                "Constraint Type",
                options=["MUTUAL_EXCLUSION", "BUSINESS_RULE"],
                help="Type of SoD constraint",
                key=kwargs.get("constraint_type_key", "constraint_type"),
            )

        with col2:
            st.subheader("Roles/Functions")

            role_a = st.text_input(
                "Role/Function A",
                placeholder="TREASURER",
                help="First role or function",
                key=kwargs.get("role_a_key", "role_a"),
            )

            role_b = st.text_input(
                "Role/Function B",
                placeholder="PAYMENT_APPROVER",
                help="Second role or function",
                key=kwargs.get("role_b_key", "role_b"),
            )

        col1, col2 = st.columns(2)
        with col1:
            severity = st.selectbox(
                "Severity Level",
                options=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                help="Severity of violation",
                key=kwargs.get("severity_key", "severity"),
            )

        with col2:
            enforced_on = st.text_input(
                "Enforced On",
                placeholder="ACCOUNTS_PAYABLE",
                help="Module or system where enforced",
                key=kwargs.get("enforced_on_key", "enforced_on"),
            )

        # Description
        st.markdown("---")
        st.subheader("Additional Information")

        description = st.text_area(
            "Description",
            placeholder="Explain the business reason for this constraint",
            height=80,
            key=kwargs.get("description_key", "description"),
        )

        return {
            "constraint_name": constraint_name,
            "constraint_type": constraint_type,
            "role_a": role_a,
            "role_b": role_b,
            "severity": severity,
            "enforced_on": enforced_on,
            "description": description,
        }


class SoDViolationFormRenderer(FormRenderer):
    """Render SoD violation reporting form."""

    def render_form(self, available_constraints: Optional[List[str]] = None, **kwargs) -> Optional[Dict[str, Any]]:
        """Render violation form fields."""
        st.subheader("Report SoD Violation")

        col1, col2 = st.columns(2)

        with col1:
            if not available_constraints:
                st.warning("No constraints available. Create constraints first.")
                return None

            constraint_name = st.selectbox(
                "Related Constraint",
                options=available_constraints,
                key=kwargs.get("constraint_name_key", "constraint_name"),
            )

            user_or_role = st.text_input(
                "User/Role with Violation",
                placeholder="john.doe or ANALYST_ROLE",
                key=kwargs.get("user_or_role_key", "user_or_role"),
            )

        with col2:
            violation_type = st.selectbox(
                "Violation Type",
                options=["DUAL_ROLE_ASSIGNMENT", "UNAUTHORIZED_ACCESS", "COMPENSATING_CONTROL"],
                help="Type of SoD violation",
                key=kwargs.get("violation_type_key", "violation_type"),
            )

            severity = st.selectbox(
                "Severity",
                options=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                key=kwargs.get("severity_key", "severity"),
            )

        col1, col2 = st.columns(2)
        with col1:
            role_a = st.text_input(
                "Role A",
                placeholder="TREASURER",
                key=kwargs.get("role_a_key", "role_a"),
            )

        with col2:
            role_b = st.text_input(
                "Role B",
                placeholder="PAYMENT_APPROVER",
                key=kwargs.get("role_b_key", "role_b"),
            )

        resolution_notes = st.text_area(
            "Resolution Notes",
            placeholder="How will this violation be addressed?",
            height=80,
            key=kwargs.get("resolution_notes_key", "resolution_notes"),
        )

        return {
            "constraint_name": constraint_name,
            "user_or_role": user_or_role,
            "violation_type": violation_type,
            "severity": severity,
            "role_a": role_a,
            "role_b": role_b,
            "resolution_notes": resolution_notes,
        }

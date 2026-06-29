"""SoD constraint and violation form components"""

from typing import Optional, List
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO
from src.domain.sod.models import ConstraintType


class SoDConstraintForm(BaseForm):
    """Form for creating SoD constraints"""

    def __init__(self, key_prefix: str = "sod_constraint"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[SoDConstraintDTO]:
        """Render form fields for constraint creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Constraint Details")

            constraint_name = st.text_input(
                "Constraint Name",
                placeholder="CANNOT_BOTH_APPROVE_AND_EXECUTE",
                help="Unique name for this constraint",
                key=self._get_key("name"),
            )

            constraint_type = st.selectbox(
                "Constraint Type",
                options=[e.value for e in ConstraintType],
                help="MUTUAL_EXCLUSION: Cannot hold both roles | TEMPORAL: Cannot use in sequence | FUNCTIONAL: Cannot perform together",
                key=self._get_key("type"),
            )

            severity = st.selectbox(
                "Severity",
                options=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                index=2,
                key=self._get_key("severity"),
            )

        with col2:
            st.subheader("Roles/Functions")

            role_a = st.text_input(
                "Role/Function A",
                placeholder="APPROVER",
                key=self._get_key("role_a"),
            )

            role_b = st.text_input(
                "Role/Function B",
                placeholder="EXECUTOR",
                key=self._get_key("role_b"),
            )

            enforced_on = st.selectbox(
                "Enforced On (optional)",
                options=["", "Database", "Schema", "Table"],
                key=self._get_key("enforced_on"),
            )

        # Description
        st.markdown("---")
        description = st.text_area(
            "Description",
            placeholder="Explain why these roles cannot coexist",
            height=100,
            key=self._get_key("description"),
        )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Create Constraint", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return SoDConstraintDTO(
                constraint_name=constraint_name,
                constraint_type=constraint_type,
                role_or_function_a=role_a,
                role_or_function_b=role_b,
                severity=severity,
                enforced_on=enforced_on if enforced_on else None,
                description=description if description else None,
            )

        return None

    def render(self) -> Optional[SoDConstraintDTO]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class SoDViolationForm(BaseForm):
    """Form for reporting SoD violations"""

    def __init__(self, available_constraints: List[str] = None, key_prefix: str = "sod_violation"):
        super().__init__(key_prefix)
        self.available_constraints = available_constraints or []

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for violation reporting"""
        st.subheader("Report SoD Violation")

        col1, col2 = st.columns(2)

        with col1:
            if not self.available_constraints:
                st.warning("No constraints available. Create constraints first.")
                return None

            constraint_name = st.selectbox(
                "Constraint Violated",
                options=self.available_constraints,
                key=self._get_key("constraint"),
            )

            user_or_role = st.text_input(
                "User/Role Affected",
                placeholder="john@company.com or ROLE_NAME",
                key=self._get_key("user_role"),
            )

            violation_type = st.radio(
                "Type",
                options=["USER", "ROLE"],
                key=self._get_key("type"),
            )

        with col2:
            role_a = st.text_input(
                "Role A Held",
                placeholder="APPROVER",
                key=self._get_key("role_a"),
            )

            role_b = st.text_input(
                "Role B Held",
                placeholder="EXECUTOR",
                key=self._get_key("role_b"),
            )

            severity = st.selectbox(
                "Severity",
                options=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                index=2,
                key=self._get_key("severity"),
            )

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("⚠️ Report Violation", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "constraint_name": constraint_name,
                "user_or_role": user_or_role,
                "violation_type": violation_type,
                "role_a": role_a,
                "role_b": role_b,
                "severity": severity,
            }

        return None

    def render(self) -> Optional[dict]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")

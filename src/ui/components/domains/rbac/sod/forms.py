"""SoD constraint and violation form components (SOLID-compliant refactor)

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
from src.ui.components.domains.rbac.sod.renderers import (
    FormRenderer,
    SoDConstraintFormRenderer,
    SoDViolationFormRenderer,
)
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO


class SoDConstraintForm(BaseComponent):
    """Form for creating SoD constraints - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "sod_constraint",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.renderer = renderer or SoDConstraintFormRenderer()

    def render(self) -> Optional[SoDConstraintDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                constraint_name_key=self._get_key("name"),
                constraint_type_key=self._get_key("type"),
                role_a_key=self._get_key("role_a"),
                role_b_key=self._get_key("role_b"),
                severity_key=self._get_key("severity"),
                enforced_on_key=self._get_key("enforced_on"),
                description_key=self._get_key("description"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Constraint", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return SoDConstraintDTO(
                    constraint_name=str(form_data["constraint_name"]) if form_data["constraint_name"] else "",
                    constraint_type=str(form_data["constraint_type"]) if form_data["constraint_type"] else "",
                    role_or_function_a=str(form_data["role_a"]) if form_data["role_a"] else "",
                    role_or_function_b=str(form_data["role_b"]) if form_data["role_b"] else "",
                    severity=str(form_data["severity"]) if form_data["severity"] else "",
                    enforced_on=str(form_data["enforced_on"]) if isinstance(form_data["enforced_on"], str) else None,
                    description=str(form_data["description"]) if isinstance(form_data["description"], str) else None,
                )

        return None


class SoDViolationForm(BaseComponent):
    """Form for reporting SoD violations - dependency injection pattern."""

    def __init__(
        self,
        available_constraints: Optional[List[str]] = None,
        key_prefix: str = "sod_violation",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.available_constraints = available_constraints or []
        self.renderer = renderer or SoDViolationFormRenderer()

    def render(self) -> Optional[SoDViolationDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                available_constraints=self.available_constraints,
                constraint_name_key=self._get_key("constraint"),
                user_or_role_key=self._get_key("user_or_role"),
                violation_type_key=self._get_key("violation_type"),
                severity_key=self._get_key("severity"),
                role_a_key=self._get_key("role_a"),
                role_b_key=self._get_key("role_b"),
                resolution_notes_key=self._get_key("resolution_notes"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Report Violation", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                constraint_name_val = str(form_data['constraint_name']) if form_data['constraint_name'] else ""
                user_or_role_val = str(form_data['user_or_role']) if form_data['user_or_role'] else ""
                violation_id = f"{user_or_role_val}_{constraint_name_val}"
                return SoDViolationDTO(
                    violation_id=violation_id,
                    constraint_name=constraint_name_val,
                    user_or_role=user_or_role_val,
                    violation_type=str(form_data["violation_type"]) if form_data["violation_type"] else "",
                    role_a=str(form_data["role_a"]) if form_data["role_a"] else "",
                    role_b=str(form_data["role_b"]) if form_data["role_b"] else "",
                    severity=str(form_data["severity"]) if form_data["severity"] else "",
                    resolution_notes=str(form_data["resolution_notes"]) if isinstance(form_data["resolution_notes"], str) else None,
                )

        return None

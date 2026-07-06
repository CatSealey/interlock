"""SoD constraint and violation form components (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Optional, List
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
                    constraint_name=form_data["constraint_name"],
                    constraint_type=form_data["constraint_type"],
                    role_or_function_a=form_data["role_a"],
                    role_or_function_b=form_data["role_b"],
                    severity=form_data["severity"],
                    enforced_on=form_data["enforced_on"] if form_data["enforced_on"] else None,
                    description=form_data["description"] if form_data["description"] else None,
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
                violation_id = f"{form_data['user_or_role']}_{form_data['constraint_name']}"
                return SoDViolationDTO(
                    violation_id=violation_id,
                    constraint_name=form_data["constraint_name"],
                    user_or_role=form_data["user_or_role"],
                    violation_type=form_data["violation_type"],
                    role_a=form_data["role_a"],
                    role_b=form_data["role_b"],
                    severity=form_data["severity"],
                    resolution_notes=form_data["resolution_notes"] if form_data["resolution_notes"] else None,
                )

        return None

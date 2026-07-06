"""RLS policy and assignment form components (SOLID-compliant refactor)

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
from src.ui.components.domains.rbac.rls.renderers import (
    FormRenderer,
    RLSPolicyFormRenderer,
    RLSAssignmentFormRenderer,
)
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO


class RLSPolicyForm(BaseComponent):
    """Form for creating RLS policies - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "rls_policy",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.renderer = renderer or RLSPolicyFormRenderer()

    def render(self) -> Optional[RLSPolicyDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                policy_name_key=self._get_key("name"),
                table_name_key=self._get_key("table"),
                policy_type_key=self._get_key("type"),
                database_name_key=self._get_key("database"),
                schema_name_key=self._get_key("schema"),
                columns_input_key=self._get_key("columns"),
                expression_key=self._get_key("expression"),
                description_key=self._get_key("description"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Policy", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                columns_list = (
                    [c.strip() for c in form_data["columns_input"].split(",") if c.strip()]
                    if form_data["columns_input"]
                    else None
                )

                return RLSPolicyDTO(
                    policy_name=form_data["policy_name"],
                    table_name=form_data["table_name"],
                    policy_type=form_data["policy_type"],
                    expression=form_data["expression"],
                    database_name=form_data["database_name"] if form_data["database_name"] else None,
                    schema_name=form_data["schema_name"] if form_data["schema_name"] else None,
                    columns_affected=columns_list,
                    description=form_data["description"] if form_data["description"] else None,
                )

        return None


class RLSAssignmentForm(BaseComponent):
    """Form for assigning RLS policies - dependency injection pattern."""

    def __init__(
        self,
        available_policies: Optional[List[str]] = None,
        key_prefix: str = "rls_assignment",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.available_policies = available_policies or []
        self.renderer = renderer or RLSAssignmentFormRenderer()

    def render(self) -> Optional[RLSAssignmentDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                available_policies=self.available_policies,
                grantee_type_key=self._get_key("grantee_type"),
                grantee_name_key=self._get_key("grantee_name"),
                policy_name_key=self._get_key("policy"),
                reason_key=self._get_key("reason"),
                exception_key=self._get_key("exception"),
                approved_by_key=self._get_key("approved_by"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Assign Policy", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return RLSAssignmentDTO(
                    assignment_id=f"{form_data['grantee_name']}_{form_data['policy_name']}",
                    policy_name=form_data["policy_name"],
                    grantee_type=form_data["grantee_type"],
                    grantee_name=form_data["grantee_name"],
                    assignment_reason=form_data["assignment_reason"] if form_data["assignment_reason"] else None,
                    is_exception=form_data["is_exception"],
                    approved_by=form_data["approved_by"],
                )

        return None

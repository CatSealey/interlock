"""RLS policy and assignment form components (SOLID-compliant refactor)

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
                columns_input = form_data.get("columns_input", "")
                columns_list = (
                    [c.strip() for c in str(columns_input).split(",") if c.strip()]
                    if isinstance(columns_input, str) and columns_input
                    else None
                )

                return RLSPolicyDTO(
                    policy_name=str(form_data["policy_name"]) if form_data["policy_name"] else "",
                    table_name=str(form_data["table_name"]) if form_data["table_name"] else "",
                    policy_type=str(form_data["policy_type"]) if form_data["policy_type"] else "",
                    expression=str(form_data["expression"]) if form_data["expression"] else "",
                    database_name=str(form_data["database_name"]) if isinstance(form_data["database_name"], str) else None,
                    schema_name=str(form_data["schema_name"]) if isinstance(form_data["schema_name"], str) else None,
                    columns_affected=columns_list,
                    description=str(form_data["description"]) if isinstance(form_data["description"], str) else None,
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
                grantee_name_val = str(form_data['grantee_name']) if form_data['grantee_name'] else ""
                policy_name_val = str(form_data['policy_name']) if form_data['policy_name'] else ""
                return RLSAssignmentDTO(
                    assignment_id=f"{grantee_name_val}_{policy_name_val}",
                    policy_name=policy_name_val,
                    grantee_type=str(form_data["grantee_type"]) if form_data["grantee_type"] else "",
                    grantee_name=grantee_name_val,
                    assignment_reason=str(form_data["assignment_reason"]) if isinstance(form_data["assignment_reason"], str) else None,
                    is_exception=bool(form_data["is_exception"]) if isinstance(form_data["is_exception"], bool) else False,
                    approved_by=str(form_data["approved_by"]) if isinstance(form_data["approved_by"], str) else None,
                )

        return None

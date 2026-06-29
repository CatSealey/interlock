"""RLS policy and assignment form components"""

from typing import Optional, List
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO
from src.domain.rls.models import PolicyType


class RLSPolicyForm(BaseForm):
    """Form for creating RLS policies"""

    def __init__(self, key_prefix: str = "rls_policy"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[RLSPolicyDTO]:
        """Render form fields for policy creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Policy Details")

            policy_name = st.text_input(
                "Policy Name",
                placeholder="MASK_EMAIL_POLICY",
                help="Unique name for this policy",
                key=self._get_key("name"),
            )

            table_name = st.text_input(
                "Table Name",
                placeholder="CUSTOMERS",
                help="Snowflake table this policy applies to",
                key=self._get_key("table"),
            )

            policy_type = st.selectbox(
                "Policy Type",
                options=[e.value for e in PolicyType],
                help="MASKING: Hide sensitive data | ROW_ACCESS: Filter rows",
                key=self._get_key("type"),
            )

        with col2:
            st.subheader("Scope")

            database_name = st.text_input(
                "Database Name",
                placeholder="ANALYTICS",
                key=self._get_key("database"),
            )

            schema_name = st.text_input(
                "Schema Name",
                placeholder="PUBLIC",
                key=self._get_key("schema"),
            )

            columns_input = st.text_input(
                "Affected Columns (comma-separated)",
                placeholder="EMAIL,PHONE",
                help="Only for masking policies",
                key=self._get_key("columns"),
            )

        # Expression
        st.markdown("---")
        st.subheader("Policy Expression")

        expression = st.text_area(
            "SQL Expression",
            placeholder="CASE WHEN current_role() = 'ANALYST' THEN true ELSE false END",
            height=120,
            help="SQL condition that controls when policy applies",
            key=self._get_key("expression"),
        )

        description = st.text_area(
            "Description",
            placeholder="Explain the purpose of this policy",
            height=80,
            key=self._get_key("description"),
        )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Create Policy", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            columns_list = (
                [c.strip() for c in columns_input.split(",") if c.strip()]
                if columns_input
                else None
            )

            return RLSPolicyDTO(
                policy_name=policy_name,
                table_name=table_name,
                policy_type=policy_type,
                expression=expression,
                database_name=database_name if database_name else None,
                schema_name=schema_name if schema_name else None,
                columns_affected=columns_list,
                description=description if description else None,
            )

        return None

    def render(self) -> Optional[RLSPolicyDTO]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class RLSAssignmentForm(BaseForm):
    """Form for assigning RLS policies"""

    def __init__(self, available_policies: List[str] = None, key_prefix: str = "rls_assignment"):
        super().__init__(key_prefix)
        self.available_policies = available_policies or []

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for policy assignment"""
        st.subheader("Assign Policy to User/Role")

        col1, col2 = st.columns(2)

        with col1:
            grantee_type = st.radio(
                "Grantee Type",
                options=["USER", "ROLE"],
                key=self._get_key("grantee_type"),
            )

            grantee_name = st.text_input(
                f"{grantee_type} Name",
                placeholder="john@company.com" if grantee_type == "USER" else "ANALYST_ROLE",
                key=self._get_key("grantee_name"),
            )

        with col2:
            if not self.available_policies:
                st.warning("No policies available. Create policies first.")
                return None

            policy_name = st.selectbox(
                "Policy to Assign",
                options=self.available_policies,
                key=self._get_key("policy"),
            )

            assignment_reason = st.text_area(
                "Reason for Assignment",
                placeholder="Why does this user/role need this policy?",
                height=80,
                key=self._get_key("reason"),
            )

        is_exception = st.checkbox(
            "🚨 Exception Assignment (requires approval)",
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
            submitted = st.form_submit_button("✅ Assign Policy", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "grantee_type": grantee_type,
                "grantee_name": grantee_name,
                "policy_name": policy_name,
                "assignment_reason": assignment_reason,
                "is_exception": is_exception,
                "approved_by": approved_by,
            }

        return None

    def render(self) -> Optional[dict]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")

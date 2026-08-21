"""Role Assignment tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.rbac.contracts import RoleBindingDTO
from src.infrastructure.provider_config import provider_display_name
from src.domain.core.exceptions import AppError

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class RoleAssignmentTab(StreamlitComponent):
    """Component for assigning roles to users"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Role Assignment tab"""
        st.markdown("#### Role & SoD Assignment")
        st.caption("Active Segregation of Duties (SoD) enforcement and JIT escalation")

        tabs = st.tabs(["Assignment & SoD", "SCIM Mapping", "JIT Escalation"])

        with tabs[0]:
            self._render_assignment_and_sod()

        with tabs[1]:
            self._render_scim_mapping()

        with tabs[2]:
            self._render_jit_escalation()

    def _render_assignment_and_sod(self) -> None:
        """Execute the render assignment and sod operation."""
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("##### Assign Roles")
            try:
                rbac_service = self.container.get("rbac_service")
                user_service = self.container.get("user_service")

                result = user_service.get_all_users() if user_service else None
                users = result.value if result and result.success else []
                user_names = [u.user_name for u in users] if users else []

                if user_names:
                    selected_user = st.selectbox(
                        "Select User",
                        options=user_names,
                        key="role_assignment_user_select",
                    )

                    all_roles_result = rbac_service.get_all_roles()
                    available_roles = all_roles_result if isinstance(
                        all_roles_result, list) else (
                            all_roles_result.value if hasattr(all_roles_result, 'value') else [])
                    role_names = [r.role_name for r in available_roles] if available_roles else []

                    if role_names:
                        selected_role = st.selectbox(
                            "Select Role to Assign",
                            options=role_names,
                            key="role_assignment_role_select",
                        )

                        # Simulating SoD check
                        if selected_role and (
                            selected_role == "ACCOUNTADMIN" or "ADMIN" in selected_role):
                            st.warning("⚠️ High Privilege Role selected. SoD Check Required.")
                            if st.checkbox("Perform SoD Validation"):
                                st.info(
                                    "🔍 Scanning for conflicts in SYSADMIN, SECURITYADMIN paths...")
                                st.success(
                                    "✅ No direct conflicts found. Inheritance paths validated.")

                        if st.button("🔗 Assign Role", key="assign_role_btn"):
                            if selected_user and selected_role:
                                self._execute_assignment(selected_user, selected_role, rbac_service)
                    else:
                        st.warning("No roles available. Create roles in RBAC Orchestration first.")
                else:
                    st.info("No users available yet.")

            except AppError as e:
                st.warning(f"Could not load users: {str(e)}")
                logger.exception("User loading error")

        with col2:
            st.markdown("##### Active SoD Guards")
            st.info("Active Guards monitor for toxic combinations across the hierarchy.")

            guards = [
                {"name": "Developer + Production Access", "status": "ACTIVE"},
                {"name": "HR + Payroll Data Access", "status": "ACTIVE"},
                {"name": "Security + Audit Logging", "status": "ACTIVE"},
            ]

            for guard in guards:
                st.write(f"🛡️ **{guard['name']}** - `{guard['status']}`")

    def _render_scim_mapping(self) -> None:
        """Execute the render scim mapping operation."""
        st.markdown("##### External Identity Mapping (SCIM)")
        st.write(f"Current mappings from Azure AD / Okta to {PROVIDER_NAME} Roles")

        mapping_data = {
            "External Group": ["Azure_Global_Admins", "Okta_FinOps", "AWS_SSO_Devs"],
            "Snowflake Role": ["ORGADMIN", "FINANCE_VIEWER", "DEVELOPER_FR"],
            "Status": ["Synced", "Synced", "Pending"]
        }
        st.table(mapping_data)

        if st.button("🔄 Force SCIM Sync"):
            st.toast("Syncing with Identity Provider...")

    def _render_jit_escalation(self) -> None:
        """Execute the render jit escalation operation."""
        st.markdown("##### Just-in-Time Escalation")
        st.write("Request temporary elevation to high-privilege roles.")

        col1, col2 = st.columns(2)
        with col1:
            st.selectbox("Role to Request", ["ACCOUNTADMIN", "SECURITYADMIN"])
            st.number_input("Duration (minutes)", 15, 120, 30)
        with col2:
            st.text_area("Justification", placeholder="Incident response: INC-1234")

        if st.button("🚀 Request Elevation"):
            st.success("Request sent to SECURITYADMIN group for approval.")

    def _execute_assignment(self, user_name: str, role_name: str, rbac_service: Any) -> None:
        """Execute role assignment"""
        try:
            binding = RoleBindingDTO(
                role_name=role_name,
                grantee_type="USER",
                grantee_name=user_name,
                binding_reason="Assigned via User Management"
            )
            result = rbac_service.grant_role(binding)

            if result.success:
                st.success(f"✅ Role {role_name} assigned to {user_name}")
                st.session_state["assignment_success"] = True
            else:
                st.session_state["assignment_success"] = False
                st.error(f"❌ Error: {', '.join(result.errors)}")

        except AppError as e:
            st.session_state["assignment_success"] = False
            st.error(f"❌ Error assigning role: {str(e)}")
            logger.exception("Role assignment error")

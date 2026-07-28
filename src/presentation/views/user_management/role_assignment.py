"""Role Assignment tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.rbac.contracts import RoleBindingDTO

logger = logging.getLogger(__name__)


class RoleAssignmentTab(StreamlitComponent):
    """Component for assigning roles to users"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Role Assignment tab"""
        st.markdown("#### Role Assignment")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Assign Roles to Users")
            try:
                rbac_service = self.container.get("rbac_service")
                user_service = self.container.get("user_service")

                result = user_service.get_all_users() if user_service else None
                users: list[Any] = result.value if result and result.success else []
                user_names: list[str] = [u.user_name for u in users] if users else []

                if user_names:
                    selected_user = st.selectbox(
                        "Select User",
                        options=user_names,
                        key="role_assignment_user_select",
                    )

                    all_roles_result = rbac_service.get_all_roles()
                    available_roles: list[Any] = all_roles_result if isinstance(all_roles_result, list) else (all_roles_result.value if hasattr(all_roles_result, 'value') else [])
                    role_names: list[str] = [r.role_name for r in available_roles] if available_roles else []

                    if role_names:
                        selected_role = st.selectbox(
                            "Select Role to Assign",
                            options=role_names,
                            key="role_assignment_role_select",
                        )

                        if st.button("🔗 Assign Role", key="assign_role_btn"):
                            if selected_user and selected_role:
                                self._execute_assignment(selected_user, selected_role, rbac_service)
                    else:
                        st.warning("No roles available. Create roles in RBAC Orchestration first.")
                else:
                    st.info("No users available yet.")

            except Exception as e:
                st.warning(f"Could not load users: {str(e)}")
                logger.exception("User loading error")

        with col2:
            st.markdown("#### Role Assignment Summary")
            st.info("Assign pre-defined roles to users for access control")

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
                st.error(f"❌ Error: {', '.join(result.errors)}")
                st.session_state["assignment_success"] = False

        except Exception as e:
            st.error(f"❌ Error assigning role: {str(e)}")
            st.session_state["assignment_success"] = False
            logger.exception("Role assignment error")

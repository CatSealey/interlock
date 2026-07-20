"""Mock Data Generator tab component for Testing Dashboard"""

import logging
from typing import Any

import pandas as pd
import streamlit as st

from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.user.contracts import UserDTO
from src.domain.rbac.models import RoleScope
from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class MockDataTab(StreamlitComponent):
    """Component for generating mock test data"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Mock Data Generator tab"""
        st.markdown("#### Generate Mock Data")

        st.markdown("""
        Generate sample governance data for testing different features.
        Data is stored in the mock repositories and available to all services.
        """)

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("👥 Generate Sample Roles", key="gen_roles_btn", width="stretch"):
                self._generate_sample_roles()

        with col2:
            if st.button("👤 Generate Sample Users", key="gen_users_btn", width="stretch"):
                self._generate_sample_users()

        with col3:
            if st.button("🗑️ Clear All Mock Data", key="clear_data_btn", width="stretch"):
                st.session_state.clear()
                st.success("✅ Mock data cleared - session state reset")
                st.rerun()

        st.divider()
        self._render_data_summary()

    def _generate_sample_roles(self) -> None:
        """Generate sample roles"""
        try:
            rbac_service = self.container.get("rbac_service")

            roles_data: list[dict[str, Any]] = [
                {"role_name": "ANALYST__READ_ONLY", "role_scope": RoleScope.ACCOUNT},
                {"role_name": "ENGINEER__DEVELOPER", "role_scope": RoleScope.DATABASE, "database_name": "ANALYTICS_DB"},
                {"role_name": "ADMIN__GOVERNANCE", "role_scope": RoleScope.ACCOUNT},
                {"role_name": "AUDIT__REVIEWER", "role_scope": RoleScope.SCHEMA, "database_name": "AUDIT_DB", "schema_name": "AUDIT_SCHEMA"},
            ]

            created = 0
            for role_data in roles_data:
                try:
                    role_dto = RoleDefinitionDTO(
                        role_name=role_data["role_name"],
                        role_scope=role_data["role_scope"] if isinstance(role_data["role_scope"], str) else role_data["role_scope"].value,
                        database_name=role_data.get("database_name"),
                        schema_name=role_data.get("schema_name"),
                        business_owner="test@example.com",
                    )
                    result = rbac_service.create_role(role_dto)
                    if result.success:
                        created += 1
                except Exception:
                    st.warning("Note: Could not create role")

            st.success(f"✅ Created {created} sample roles")

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.exception("Error generating roles")

    def _generate_sample_users(self) -> None:
        """Generate sample users"""
        try:
            user_service = self.container.get("user_service")

            users_data = [
                {"user_name": "ALICE.ANALYST", "user_type": "STANDARD_USER", "email": "alice@example.com"},
                {"user_name": "BOB.ENGINEER", "user_type": "STANDARD_USER", "email": "bob@example.com"},
                {"user_name": "SERVICE_ACCOUNT", "user_type": "SERVICE_PRINCIPAL", "email": "service@example.com"},
                {"user_name": "AUDIT_BOT", "user_type": "SERVICE_PRINCIPAL", "email": "audit@example.com"},
            ]

            created = 0
            for user_data in users_data:
                try:
                    user_dto = UserDTO(
                        user_name=user_data["user_name"],
                        user_type=user_data["user_type"],
                        email=user_data["email"],
                    )
                    result = user_service.create_user(user_dto)
                    if result.success:
                        created += 1
                except Exception as e:
                    st.warning(f"Note: {str(e)[:100]}")

            st.success(f"✅ Created {created} sample users")

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.exception("Error generating users")

    def _render_data_summary(self) -> None:
        """Render summary of mock data"""
        st.markdown("#### Mock Data Summary")

        try:
            rbac_service = self.container.get("rbac_service")
            rls_service = self.container.get("rls_service")
            sod_service = self.container.get("sod_service")
            user_service = self.container.get("user_service")

            roles_result = rbac_service.get_all_roles()
            users_result = user_service.get_all_users()
            policies_result = rls_service.get_all_policies()
            constraints_result = sod_service.get_all_constraints()

            roles_count = len(roles_result.value) if roles_result.is_success() and roles_result.value else 0
            users_count = len(users_result.value) if users_result.is_success() and users_result.value else 0
            policies_count = len(policies_result.value) if policies_result.is_success() and policies_result.value else 0
            constraints_count = len(constraints_result.value) if constraints_result.is_success() and constraints_result.value else 0

            data_summary = pd.DataFrame(
                {
                    "Entity Type": ["Roles", "Users", "RLS Policies", "SoD Constraints"],
                    "Count": [roles_count, users_count, policies_count, constraints_count],
                }
            )

            st.dataframe(data_summary, width="stretch", hide_index=True)  

        except Exception:
            st.info("Initialize services to see data summary")
            logger.exception("Error rendering data summary")

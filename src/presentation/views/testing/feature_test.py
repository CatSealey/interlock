"""Feature Testing tab component for Testing Dashboard"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class FeatureTestTab(StreamlitComponent):
    """Component for testing individual features with synthetic data"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Feature Testing tab"""
        st.markdown("#### Feature Testing")

        st.markdown("""
        Test individual InterLock features with mock data.
        Select a feature and run tests to verify functionality.
        """)

        # Feature selection
        features = {
            "RBAC": "Test role creation, assignment, and validation",
            "RLS": "Test row-level security policies",
            "SoD": "Test separation of duties constraints",
            "User Management": "Test user lifecycle management",
            "Health Checks": "Test health monitoring",
        }

        selected_feature = st.selectbox("Select Feature to Test", list(features.keys()), label_visibility="collapsed")

        st.info(features[selected_feature])
        st.divider()

        # Feature-specific tests
        if selected_feature == "RBAC":
            self._test_rbac()
        elif selected_feature == "RLS":
            self._test_rls()
        elif selected_feature == "SoD":
            self._test_sod()
        elif selected_feature == "User Management":
            self._test_user_management()
        elif selected_feature == "Health Checks":
            self._test_health_checks()

    def _test_rbac(self) -> None:
        """Test RBAC feature"""
        st.markdown("### RBAC Feature Tests")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Test 1: Create Role**")
            if st.button("Run Test", key="test_rbac_create"):
                try:
                    rbac_service = self.container.get("rbac_service")
                    from src.domain.rbac.contracts import RoleDefinitionDTO
                    from src.domain.rbac.models import RoleScope

                    role_dto = RoleDefinitionDTO(
                        role_name="TEST__DEMO_ROLE",
                        role_scope=RoleScope.ACCOUNT.value,
                        business_owner="test@example.com",
                    )
                    result = rbac_service.create_role(role_dto)

                    if result.success:
                        st.success("✅ Role created successfully")
                    else:
                        st.warning(f"⚠️ {result.error}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

        with col2:
            st.markdown("**Test 2: Validate Role Hierarchy**")
            if st.button("Run Test", key="test_rbac_hierarchy"):
                try:
                    rbac_service = self.container.get("rbac_service")
                    roles_result = rbac_service.get_all_roles()
                    roles = roles_result.value if roles_result.is_success() else []

                    if roles and len(roles) > 0:
                        st.success(f"✅ Found {len(roles)} roles in hierarchy")
                        for role in roles[:3]:
                            st.caption(f"• {role.role_name}")
                    else:
                        st.info("ℹ️ No roles found - create some first")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

    def _test_rls(self) -> None:
        """Test RLS feature"""
        st.markdown("### RLS Feature Tests")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Test 1: Create Policy**")
            if st.button("Run Test", key="test_rls_create"):
                try:
                    rls_service = self.container.get("rls_service")
                    from src.domain.rls.contracts import RLSPolicyDTO

                    policy_dto = RLSPolicyDTO(
                        policy_name="TEST__CUSTOMER_POLICY",
                        table_name="CUSTOMERS",
                        policy_type="ROW_ACCESS_POLICY",
                        expression="CURRENT_USER() = OWNER_ID",
                        database_name="TEST_DB",
                        schema_name="TEST_SCHEMA",
                        description="Test row access policy",
                    )
                    result = rls_service.create_row_access_policy(policy_dto)

                    if result.success:
                        st.success("✅ Policy created successfully")
                    else:
                        st.warning(f"⚠️ {result.error}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

        with col2:
            st.markdown("**Test 2: Get All Policies**")
            if st.button("Run Test", key="test_rls_list"):
                try:
                    rls_service = self.container.get("rls_service")
                    result = rls_service.get_all_policies()

                    policies: list[Any] = result.value if hasattr(result, "value") else []
                    if policies and len(policies) > 0:
                        st.success(f"✅ Found {len(policies)} policies")
                        for policy in policies[:3]:
                            st.caption(f"• {policy.policy_name}")
                    else:
                        st.info("ℹ️ No policies found - create some first")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

    def _test_sod(self) -> None:
        """Test SoD feature"""
        st.markdown("### SoD Feature Tests")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Test 1: Create Constraint**")
            if st.button("Run Test", key="test_sod_create"):
                try:
                    sod_service = self.container.get("sod_service")
                    from src.domain.sod.contracts import SoDConstraintDTO

                    constraint_dto = SoDConstraintDTO(
                        constraint_name="TEST__INCOMPATIBLE_ROLES",
                        constraint_type="INCOMPATIBLE_ROLES",
                        role_or_function_a="ANALYST__READ_ONLY",
                        role_or_function_b="ADMIN__FULL_ACCESS",
                        severity="HIGH",
                    )
                    result = sod_service.create_constraint(constraint_dto)

                    if result.success:
                        st.success("✅ Constraint created successfully")
                    else:
                        st.warning(f"⚠️ {result.error}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

        with col2:
            st.markdown("**Test 2: Check for Conflicts**")
            if st.button("Run Test", key="test_sod_check"):
                try:
                    sod_service = self.container.get("sod_service")
                    result = sod_service.get_all_constraints()

                    constraints: list[Any] = result.value if hasattr(result, "value") else []
                    if constraints and len(constraints) > 0:
                        st.success(f"✅ Found {len(constraints)} constraints")
                        for constraint in constraints[:3]:
                            st.caption(f"• {constraint.constraint_name}")
                    else:
                        st.info("ℹ️ No constraints found")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

    def _test_user_management(self) -> None:
        """Test User Management feature"""
        st.markdown("### User Management Feature Tests")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Test 1: Create User**")
            if st.button("Run Test", key="test_user_create"):
                try:
                    user_service = self.container.get("user_service")
                    from src.domain.user.contracts import UserDTO

                    user_dto = UserDTO(
                        user_name="TEST_USER",
                        user_type="STANDARD_USER",
                        email="testuser@example.com",
                    )
                    result = user_service.create_user(user_dto)

                    if result.success:
                        st.success("✅ User created successfully")
                    else:
                        st.warning(f"⚠️ {result.error}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

        with col2:
            st.markdown("**Test 2: List All Users**")
            if st.button("Run Test", key="test_user_list"):
                try:
                    user_service = self.container.get("user_service")
                    result = user_service.get_all_users()

                    users: list[Any] = result.value if hasattr(result, "value") else []
                    if users and len(users) > 0:
                        st.success(f"✅ Found {len(users)} users")
                        for user in users[:3]:
                            st.caption(f"• {user.user_name}")
                    else:
                        st.info("ℹ️ No users found")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

    def _test_health_checks(self) -> None:
        """Test Health Checks feature"""
        st.markdown("### Health Check Tests")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Test 1: Check Service Health**")
            if st.button("Run Test", key="test_health_service"):
                try:
                    health_check_service = self.container.get("health_check_service")
                    result = health_check_service.check_service_health()

                    if result.success:
                        st.success("✅ Services are healthy")
                    else:
                        st.warning(f"⚠️ {result.error}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

        with col2:
            st.markdown("**Test 2: Check Dormancy**")
            if st.button("Run Test", key="test_health_dormancy"):
                try:
                    health_check_service = self.container.get("health_check_service")
                    result = health_check_service.check_dormancy()

                    if result.success:
                        st.success("✅ Dormancy check completed")
                    else:
                        st.warning(f"⚠️ {result.error}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:100]}")

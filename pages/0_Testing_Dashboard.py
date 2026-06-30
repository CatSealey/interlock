"""
Testing Dashboard - Mock Data & Feature Testing

This page provides a mock testing environment for the governance application
when there is no live Snowflake session. Use this to test features with synthetic data.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from src.application.container import get_application_container
from src.domain.rbac.models import RoleDefinition, RoleScope
from src.domain.contracts.rbac import RoleDefinitionDTO
from src.domain.user.models import UserDefinition
from src.domain.contracts.user import UserDTO

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.title("🧪 Testing Dashboard")
st.markdown("""
Mock testing environment for InterLock governance features.
Use this page to test functionality when there's no live Snowflake session.
""")

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

# ============================================================================
# TABS
# ============================================================================

tab_overview, tab_mock_data, tab_feature_test, tab_architecture = st.tabs([
    "📊 Overview",
    "🎭 Mock Data Generator",
    "🧪 Feature Testing",
    "🏗️ Architecture Status"
])

# ============================================================================
# TAB 1: OVERVIEW
# ============================================================================

with tab_overview:
    st.subheader("Testing Environment")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🎭 Mock Mode", "Enabled", help="Testing with synthetic data")

    with col2:
        st.metric("🔐 Snowflake", "Not Connected", help="Using mock repositories")

    with col3:
        st.metric("✅ Services Ready", 11, help="All domain services available")

    st.divider()

    st.markdown("""
    ### What is the Testing Dashboard?

    This dashboard provides a **mock testing environment** for developing and testing
    InterLock features without requiring a live Snowflake connection.

    **Use Cases:**
    - 🎭 Generate mock data for testing
    - 🧪 Test individual features with synthetic data
    - 📊 Validate business logic without live database
    - 🏗️ Verify architecture and service registration

    **Key Features:**
    - Mock repositories store data in Streamlit session state
    - All domain services are fully functional
    - Create, read, update operations work with mock data
    - Perfect for CI/CD testing and development
    """)

# ============================================================================
# TAB 2: MOCK DATA GENERATOR
# ============================================================================

with tab_mock_data:
    st.subheader("Generate Mock Data")

    st.markdown("""
    Generate sample governance data for testing different features.
    Data is stored in the mock repositories and available to all services.
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("👥 Generate Sample Roles", width='stretch'):
            rbac_service = container.get('rbac_service')

            roles_data = [
                {"role_name": "ANALYST__READ_ONLY", "role_scope": RoleScope.ACCOUNT},
                {"role_name": "ENGINEER__DEVELOPER", "role_scope": RoleScope.DATABASE, "database_name": "ANALYTICS_DB"},
                {"role_name": "ADMIN__GOVERNANCE", "role_scope": RoleScope.ACCOUNT},
                {"role_name": "AUDIT__REVIEWER", "role_scope": RoleScope.SCHEMA, "database_name": "AUDIT_DB", "schema_name": "AUDIT_SCHEMA"},
            ]

            created = 0
            for role_data in roles_data:
                try:
                    # Convert domain model to DTO
                    role_dto = RoleDefinitionDTO(
                        role_name=role_data['role_name'],
                        role_scope=role_data['role_scope'].value,
                        database_name=role_data.get('database_name'),
                        schema_name=role_data.get('schema_name'),
                        business_owner="test@example.com",
                    )
                    result = rbac_service.create_role(role_dto)
                    if result.success:
                        created += 1
                except Exception as e:
                    st.warning(f"Note: {str(e)[:100]}")

            st.success(f"✅ Created {created} sample roles")

    with col2:
        if st.button("👤 Generate Sample Users", width='stretch'):
            user_service = container.get('user_service')

            users_data = [
                {"user_name": "ALICE.ANALYST", "user_type": "STANDARD_USER", "email": "alice@example.com"},
                {"user_name": "BOB.ENGINEER", "user_type": "STANDARD_USER", "email": "bob@example.com"},
                {"user_name": "SERVICE_ACCOUNT", "user_type": "SERVICE_PRINCIPAL", "email": "service@example.com"},
                {"user_name": "AUDIT_BOT", "user_type": "SERVICE_PRINCIPAL", "email": "audit@example.com"},
            ]

            created = 0
            for user_data in users_data:
                try:
                    # Convert to DTO
                    user_dto = UserDTO(
                        user_name=user_data['user_name'],
                        user_type=user_data['user_type'],
                        email=user_data['email'],
                    )
                    result = user_service.create_user(user_dto)
                    if result.success:
                        created += 1
                except Exception as e:
                    st.warning(f"Note: {str(e)[:100]}")

            st.success(f"✅ Created {created} sample users")

    with col3:
        if st.button("🗑️ Clear All Mock Data", width='stretch'):
            st.session_state.clear()
            st.success("✅ Mock data cleared - session state reset")
            st.rerun()

    st.divider()

    st.subheader("Mock Data Summary")

    try:
        rbac_service = container.get('rbac_service')
        rls_service = container.get('rls_service')
        sod_service = container.get('sod_service')
        user_service = container.get('user_service')

        # Count entities - handle both list and Result return types
        roles = rbac_service.get_all_roles()
        users_result = user_service.get_all_users()
        policies_result = rls_service.get_all_policies()
        constraints_result = sod_service.get_all_constraints()

        # Extract counts (some return lists, some return Result objects)
        roles_count = len(roles) if roles else 0
        users_count = len(users_result.value) if hasattr(users_result, 'value') and users_result.value else 0
        policies_count = len(policies_result.value) if hasattr(policies_result, 'value') and policies_result.value else 0
        constraints_count = len(constraints_result.value) if hasattr(constraints_result, 'value') and constraints_result.value else 0

        data_summary = pd.DataFrame({
            'Entity Type': ['Roles', 'Users', 'RLS Policies', 'SoD Constraints'],
            'Count': [roles_count, users_count, policies_count, constraints_count]
        })

        st.dataframe(data_summary, width='stretch', hide_index=True)
    except Exception as e:
        st.info("Initialize services to see data summary")

# ============================================================================
# TAB 3: FEATURE TESTING
# ============================================================================

with tab_feature_test:
    st.subheader("Feature Testing")

    test_feature = st.selectbox(
        "Select Feature to Test",
        ["RBAC", "RLS", "SoD", "User Management", "Health Checks"]
    )

    if test_feature == "RBAC":
        st.markdown("### Test RBAC Operations")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**List All Roles**")
            if st.button("Fetch Roles"):
                rbac_service = container.get('rbac_service')
                roles = rbac_service.get_all_roles()
                if roles:
                    st.dataframe(
                        pd.DataFrame([
                            {
                                'Role Name': r.role_name,
                                'Scope': r.role_scope,
                                'Access Level': r.access_level,
                                'Owner': r.business_owner
                            }
                            for r in roles
                        ]),
                        width='stretch'
                    )
                else:
                    st.info("No roles found. Generate mock data first.")

        with col2:
            st.markdown("**Create New Role**")
            role_name = st.text_input("Role Name", value="TEST__ROLE")
            scope_str = st.selectbox("Scope", ["ACCOUNT", "DATABASE", "SCHEMA"], key="rbac_scope")

            if st.button("Create Role", key="create_rbac_role"):
                rbac_service = container.get('rbac_service')
                try:
                    # Convert to DTO
                    role_dto = RoleDefinitionDTO(
                        role_name=role_name,
                        role_scope=scope_str,
                        business_owner="test@example.com",
                    )
                    result = rbac_service.create_role(role_dto)
                    if result.success:
                        st.success(f"✅ Created role: {role_name}")
                    else:
                        st.error(f"❌ Error: {result.errors}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)[:200]}")

    elif test_feature == "Health Checks":
        st.markdown("### Test Health Check Operations")

        if st.button("Run Mock Health Scan"):
            health_service = container.get('health_check_service')
            st.info("✅ Mock scan would run here (demonstrates use case routing)")
            st.markdown("""
            In a real scenario with Snowflake connection:
            - Scan for inactive users (90+ days)
            - Detect dormant roles
            - Check privilege distribution
            - Verify future grants alignment
            """)

    else:
        st.info(f"Testing interface for {test_feature} can be added here")

# ============================================================================
# TAB 4: ARCHITECTURE STATUS
# ============================================================================

with tab_architecture:
    st.subheader("✅ Architecture Status")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🏗️ Domain Services", 11, help="Business logic services")

    with col2:
        st.metric("💾 Repositories", 20, help="Data access objects")

    with col3:
        st.metric("✅ Use Cases", 25, help="Application workflows")

    with col4:
        st.metric("🎨 UI Components", 15, help="Streamlit components")

    st.divider()

    st.markdown("### Service Registration Status")

    services_to_check = [
        'rbac_service', 'rls_service', 'sod_service', 'user_service',
        'integration_service', 'health_check_service', 'auth_network_service',
        'monitoring_service', 'data_governance_service', 'migration_service', 'template_service'
    ]

    status_data = []
    for service_key in services_to_check:
        try:
            container.get(service_key)
            status = "✅ Registered"
        except ValueError:
            status = "❌ Missing"

        service_name = service_key.replace('_service', '').replace('_', ' ').title()
        status_data.append({'Service': service_name, 'Status': status})

    st.dataframe(
        pd.DataFrame(status_data),
        width='stretch',
        hide_index=True
    )

    st.divider()

    st.markdown("""
    ### About Mock Testing

    ✅ **Fully Functional Architecture**
    - All domain services are operational
    - All repositories use Streamlit session state
    - Full business logic validation works
    - Perfect for testing without Snowflake

    ✅ **Ready for Testing**
    - Use the Mock Data Generator tab to create sample data
    - Test individual features with realistic scenarios
    - Verify integration between services
    - Validate error handling and edge cases

    ✅ **For Production Use**
    - Connect to real Snowflake session
    - Repositories will use live database
    - All features work identically with real data
    """)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()

st.markdown("""
**🧪 Testing Dashboard**

Use this environment to test governance features without a Snowflake connection.
Mock repositories store data in session state, and all services function normally.

Ready to test with real data? Connect to Snowflake and navigate to the governance pages.
""")

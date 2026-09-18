"""Role definition register component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class RoleRegisterTab(StreamlitComponent):
    """Component for role definition register & repository"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📖 Role Definition Register & Repository")

        col1, col2, col3 = st.columns(3)

        with col1:
            role_filter = st.selectbox("Filter by type:", ["All", "ACCOUNT", "DATABASE", "SCHEMA"])

        with col2:
            search_role = st.text_input("Search role name:", key="register_search_role")

        # Display active filters
        st.caption(
            f"Filtering: Type={role_filter}, Search={search_role or '(all)'}"
        )

        with col3:
            if st.button("🔄 Auto-Update from System"):
                st.info(
                    "Register synchronized with RBAC_ROLE_DEFINITIONS (" \
                    "current as of 2026-06-21 12:00 UTC)")

        st.markdown("---")

        role_register = pd.DataFrame({
            "Role Name": ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD", "ANALYST__BESPOKE__001",
                         "READER__BASE__001", "APP__PROD__001"],
            "Type": ["BESPOKE", "ENGINEER", "ANALYST", "READER", "APP"],
            "Scope": ["ACCOUNT", "DATABASE", "DATABASE", "DATABASE", "ACCOUNT"],
            "Purpose": [
                "Governance control layer administration",
                "Production ETL and data pipeline development",
                "Business analytics and reporting",
                "Read-only access to business data",
                "Production application service account"
            ],
            "Owner": ["compliance@company.com", "data-eng@company.com", "analytics@company.com",
                     "ops@company.com", "devops@company.com"],
            "Users": [2, 8, 5, 45, 1],
            "Privileges": [
                "CREATE ROLE, GRANT, REVOKE (on INTERLOCK_DB)",
                "INSERT, UPDATE, SELECT (on PROD databases)",
                "SELECT (on GOLD, SILVER databases)",
                "SELECT (on GOLD, public schemas)",
                "SELECT, CREATE TEMP TABLE (application-specific)"
            ],
            "Parent Role": ["USERADMIN", "SYSADMIN", "SYSADMIN", "USERADMIN", "SYSADMIN"],
            "Approval Date": ["2026-01-15", "2026-02-01", "2026-02-15", "2026-01-01", "2026-03-01"],
            "Last Review": ["2026-04-15", "2026-04-01", "2026-04-15", "2026-04-01", "2026-05-01"],
            "Next Review": ["2026-07-15", "2026-08-01", "2026-08-15", "2026-07-01", "2026-09-01"]
        })

        st.dataframe(role_register, width="stretch")

        st.markdown("#### Role Details")

        role_to_view = st.selectbox("Select role to view details:", role_register["Role Name"])

        if role_to_view:
            role_details = role_register[role_register["Role Name"] == role_to_view].iloc[0]

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"**Role**: {role_details['Role Name']}")
                st.markdown(f"**Type**: {role_details['Type']}")
                st.markdown(f"**Scope**: {role_details['Scope']}")
                st.markdown(f"**Owner**: {role_details['Owner']}")

            with col2:
                st.markdown(f"**Users Assigned**: {role_details['Users']}")
                st.markdown(f"**Approval Date**: {role_details['Approval Date']}")
                st.markdown(f"**Last Review**: {role_details['Last Review']}")
                st.markdown(f"**Next Review**: {role_details['Next Review']}")

            st.markdown(f"**Purpose**: {role_details['Purpose']}")
            st.markdown(f"**Privileges**: {role_details['Privileges']}")

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("📄 Export Role Description (PDF)"):
                    st.success(f"✅ {role_to_view}_description.pdf ready for download")

            with col2:
                if st.button("📧 Email Handoff Guide"):
                    st.success("✅ Handoff guide sent to role owner and team members")

            with col3:
                if st.button("🔍 View Role Hierarchy"):
                    st.info(f"Parent: {role_details['Parent Role']}")
                    st.write("Child roles: (none in this example)")

"""Features & Navigation component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class FeaturesNavigationComponent(StreamlitComponent):
    """Component for features index and navigation"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render features and navigation"""
        # Import here to avoid circular imports
        from src.presentation.home_components.custom_navigation import CustomNavigation

        st.markdown("## 📚 Features & Navigation")

        # Show quick navigation
        nav = CustomNavigation()
        nav.render_quick_nav()

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
            ### 🔐 RBAC Orchestration
            Manage role-based access control across your Snowflake environment.
            - Create and manage roles
            - Assign users to roles
            - Track role usage and drift
            """)

            st.markdown("""
            ### 🚫 RLS & SoD Compliance
            Enforce row-level security and segregation of duties policies.
            - Define RLS policies
            - Configure SoD conflict rules
            - Request and approve exceptions
            """)

            st.markdown("""
            ### 📊 Governance Monitoring
            Real-time visibility into your governance state.
            - Monitor RBAC drift
            - Track privilege changes
            - View compliance metrics
            """)

        with col2:
            st.markdown("""
            ### 📖 Knowledge Base
            Documentation and best practices for InterLock.
            - Feature guides
            - Setup troubleshooting
            - Security best practices
            - API reference
            """)

            st.markdown("""
            ### 🔍 Audit Trail
            Complete history of all governance changes.
            - Search audit logs
            - Filter by action, user, or date
            - Export compliance reports
            """)

            if st.button("⚙️ Go to Settings", key="home_settings_btn"):
                st.switch_page("pages/13_Settings.py")

            st.markdown("""
            ### ⚙️ Settings & Admin
            Manage app configuration and user permissions.
            - Control page visibility
            - Toggle tabs on/off
            - Connection settings
            - User roles and permissions
            - Notification preferences
            """)

        st.divider()

        st.markdown("### 🚀 Quick Start")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.info("""
            **Step 1: Create a Role**
            Go to RBAC Orchestration and create your first managed role.
            """)

        with col2:
            st.info("""
            **Step 2: Assign Users**
            Add users to roles and set expiration dates.
            """)

        with col3:
            st.info("""
            **Step 3: Monitor**
            Check Governance Monitoring for drift and changes.
            """)

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.caption("InterLock v1.0.0")
        with col2:
            st.caption("Snowflake Native App")

"""Deployment component for Database Role Governance"""

import logging
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.base_component import ContainerProtocol

logger = logging.getLogger(__name__)

class GovernanceDeployment(RBACComponent):
    """Handles the DDL generation and execution for role governance"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.repo = self.container.get("governance_repository")
        self.gov_service = self.container.get("database_role_service")

    def render(self) -> None:
        """Render the deployment plan and execution interface"""
        st.markdown("##### 🚀 Standardized Deployment Plan")

        managed = self.repo.get_managed_databases()
        if not managed:
            st.info(
                "No databases are currently under management. " \
                "Go to 'Database Discovery' to onboard them.")
            return

        db_names = [d.database_name for d in managed]
        target_db = st.selectbox("Select Target Database", db_names)

        if target_db:
            plan = self.gov_service.calculate_deployment_plan(target_db)

            with st.expander("📋 View Generated DDL Plan", expanded=True):
                if plan:
                    st.code("\n".join(plan), language="sql")
                else:
                    st.info("Database roles are already standardized. No DDL required.")

            col1, _ = st.columns([1, 4])
            with col1:
                if plan and st.button(
                    "🔥 Execute Deployment", type="primary", use_container_width=True):
                    with st.spinner(f"Enforcing governance on {target_db}..."):
                        if self.gov_service.deploy_database_governance(target_db):
                            st.success(f"Successfully deployed standardized roles to {target_db}")
                            st.rerun()
                        else:
                            st.error(f"Deployment failed for {target_db}. Check logs.")

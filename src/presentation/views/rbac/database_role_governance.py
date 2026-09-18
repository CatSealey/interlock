"""Database Role Governance Tab - Automated Standardized Access Control"""

import logging
import streamlit as st
from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.governance_discovery import GovernanceDiscovery
from src.presentation.views.rbac.components.governance_catalog import GovernanceCatalog
from src.presentation.views.rbac.components.governance_deployment import GovernanceDeployment
from src.presentation.views.rbac.components.governance_audit import GovernanceAudit
from src.presentation.views.rbac.components.governance_diagnostics import GovernanceDiagnostics

logger = logging.getLogger(__name__)

class DatabaseRoleGovernanceTab(RBACComponent):
    """Component for managing automated database roles and standardized governance"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.discovery = GovernanceDiscovery(container)
        self.catalog = GovernanceCatalog(container)
        self.deployment = GovernanceDeployment(container)
        self.audit = GovernanceAudit(container)
        self.diagnostics = GovernanceDiagnostics(container)

    def render(self) -> None:
        """Render the Database Role Governance interface"""
        st.markdown("#### 🛡️ Database Role Governance")
        st.caption("Automate standardized database roles and access c" \
        "ontrol inheritance across your data platform.")

        # Run setup/diagnostics (hidden sidebar tasks)
        self.diagnostics.render()

        tab_catalog, tab_discovery, tab_deployment, tab_audit = st.tabs([
            "📋 Role Catalog",
            "🔍 Database Discovery",
            "🚀 Standardized Deployment",
            "📋 Audit Trail"
        ])

        with tab_catalog:
            self.catalog.render()

        with tab_discovery:
            self.discovery.render()

        with tab_deployment:
            self.deployment.render()

        with tab_audit:
            self.audit.render()

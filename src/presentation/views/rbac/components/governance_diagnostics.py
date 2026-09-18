"""Diagnostics and Setup component for Database Role Governance"""

import logging
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.base_component import ContainerProtocol
from src.infrastructure.provider_config import provider_display_name

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)

class GovernanceDiagnostics(RBACComponent):
    """Handles governance table initialization and health checks"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.repo = self.container.get("governance_repository")

    def render(self) -> None:
        """Render initialization and drop-check sidebar buttons/warnings"""
        # Table Initialization
        if st.sidebar.button(
            "🛠️ Initialize Governance Tables",
            help="Create the necessary control tables if missing"):
            if self.repo.initialize_governance_tables():
                st.toast("✅ Governance tables initialized successfully.")
            else:
                st.error("❌ Failed to initialize governance tables.")

        # Drop detection
        self._check_dropped_databases()

    def _check_dropped_databases(self) -> None:
        """Cleanup databases that no longer exist in the provider"""
        managed = {db.database_name for db in self.repo.get_managed_databases()}
        if not managed:
            return

        # Catalog inspection is provider-specific, so it comes from the gateway
        actual = set(self.container.get("rbac_executor").list_databases())
        if not actual:
            return

        dropped = managed - actual

        if dropped:
            st.warning(
                f"⚠️ {len(dropped)} dropped database(s) detected: {', '.join(sorted(dropped))}")
            if st.button("🧹 Clean Up Control Table", key="diag_cleanup_btn"):
                for db in dropped:
                    self.repo.update_managed_database(db, False)
                st.rerun()

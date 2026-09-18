"""Audit trail component for Database Role Governance"""

import logging
import streamlit as st
import pandas as pd
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.base_component import ContainerProtocol

logger = logging.getLogger(__name__)

class GovernanceAudit(RBACComponent):
    """Handles the audit trail display for governance actions"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.repo = self.container.get("governance_repository")

    def render(self) -> None:
        """Render the audit view"""
        st.markdown("##### 📜 Governance Audit Trail")
        st.info("Log of all automated deployment and standardization actions.")

        audit_logs = self.repo.get_standardized_audit_trail(limit=50)
        if not audit_logs:
            st.info("No audit logs found.")
            return

        df = pd.DataFrame(audit_logs)
        # Using column names from the standardized audit table
        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "CHANGED_AT": st.column_config.DatetimeColumn("Event Time"),
                "ACTION": "Action",
                "OBJECT_ID": "Target",
                "OBJECT_TYPE": "Type",
                "CHANGED_BY": "Performed By",
                "REASON": "Reason"
            }
        )

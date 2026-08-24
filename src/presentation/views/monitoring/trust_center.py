"""Trust center monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class TrustCenterTab(StreamlitComponent):
    """Component for trust center monitoring"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🏥 Trust Center & Compliance")

        st.metric("Overall Trust Score", "A+")

        st.markdown("### Compliance Status")
        compliance = {
            "Standard": ["SOC 2 Type II", "HIPAA", "PCI-DSS", "ISO 27001"],
            "Status": ["✅ Compliant", "✅ Compliant", "✅ Compliant", "✅ Compliant"],
            "Last Audit": ["Jan 2026", "Mar 2026", "Feb 2026", "Jan 2026"]
        }
        st.dataframe(compliance, width="stretch", hide_index=True)

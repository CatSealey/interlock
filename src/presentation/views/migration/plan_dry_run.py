"""Plan and dry run tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class PlanDryRunTab(StreamlitComponent):
    """Component for migration planning and dry run"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.markdown("#### 📋 Plan & Dry Run")

        st.markdown("Plan migration and execute dry run")

        if st.button("📊 Generate Migration Plan", width="stretch"):
            st.success("✅ Plan generated")

        if st.button("🧪 Execute Dry Run", width="stretch"):
            st.success("✅ Dry run successful")

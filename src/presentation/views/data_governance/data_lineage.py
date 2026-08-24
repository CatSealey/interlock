"""Data lineage tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class DataLineageTab(StreamlitComponent):
    """Component for data lineage tracking"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🔀 Data Lineage & Tracking")

        st.markdown("Visualize data flow and dependencies across the organization")

        st.markdown("### Lineage Search")
        search_asset = st.text_input("Search asset", placeholder="CUSTOMERS_DB.TRANSACTIONS")

        if search_asset:
            st.markdown(f"### Lineage for `{search_asset}`")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Source Systems**")
                st.write("• ETL Pipeline (Matillion)")
                st.write("• API Integration (REST)")

            with col2:
                st.markdown("**Downstream Uses**")
                st.write("• Analytics Dashboard")
                st.write("• ML Model Training")

        st.divider()
        st.markdown("### Lineage Graph")
        st.info("🔗 Interactive lineage visualization enables end-to-end data tracking")

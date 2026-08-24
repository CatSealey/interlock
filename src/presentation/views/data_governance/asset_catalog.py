"""Asset catalog tab component"""

import logging

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class AssetCatalogTab(StreamlitComponent):
    """Component for asset catalog management"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📚 Asset Catalog Management")

        st.markdown("Register and manage data assets across the organization")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Assets", "1,247", "+15 ↑")

        with col2:
            st.metric("Cataloged", "89%")

        with col3:
            st.metric("Sensitive Data", "342 assets")

        st.divider()

        st.markdown("### Recent Assets")
        assets_df: pd.DataFrame = pd.DataFrame({
            "Asset Name": ["CUSTOMERS_DB", "TRANSACTIONS_TABLE", "USER_PROFILES_VIEW"],
            "Type": ["Database", "Table", "View"],
            "Owner": ["Data Team", "Finance Team", "Analytics Team"],
            "Classification": ["Public", "Confidential", "Restricted"],
            "Cataloged": ["✅", "✅", "✅"]
        })
        st.dataframe(assets_df, width="stretch", hide_index=True)

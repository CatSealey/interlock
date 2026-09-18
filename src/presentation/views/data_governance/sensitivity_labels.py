"""Sensitivity labels tab component"""

import logging

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class SensitivityLabelsTab(StreamlitComponent):
    """Component for data sensitivity classification"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🏷️ Data Classification & Sensitivity Labels")

        st.markdown("Classify data assets by sensitivity level")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Sensitivity Levels")
            st.write("🟢 **Public** — No restrictions")
            st.write("🟡 **Internal** — Employees only")
            st.write("🔴 **Confidential** — Limited access")
            st.write("⚫ **Restricted** — Highly sensitive")

        with col2:
            st.markdown("### Classification Summary")
            summary_df: pd.DataFrame = pd.DataFrame({
                "Level": ["Public", "Internal", "Confidential", "Restricted"],
                "Assets": [342, 485, 156, 28],
                "Coverage": ["27%", "39%", "13%", "2%"]
            })
            st.dataframe(summary_df, width="stretch", hide_index=True)

        st.divider()

        st.markdown("### Label Assets")
        asset = st.selectbox("Select asset to label", ["CUSTOMERS", "TRANSACTIONS", "PRODUCTS"])
        label = st.selectbox(
            "Sensitivity level", ["Public", "Internal", "Confidential", "Restricted"])

        if st.button("🏷️ Apply Label", width="stretch"):
            st.success(f"✅ Labeled {asset} as {label}")

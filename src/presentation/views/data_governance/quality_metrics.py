"""Quality metrics tab component"""

import logging

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class QualityMetricsTab(StreamlitComponent):
    """Component for data quality metrics"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📊 Data Quality Metrics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Overall Quality", "94%", "+2% ↑")

        with col2:
            st.metric("Completeness", "98%")

        with col3:
            st.metric("Accuracy", "96%")

        with col4:
            st.metric("Timeliness", "92%")

        st.divider()

        st.markdown("### Quality Issues")
        issues_df: pd.DataFrame = pd.DataFrame({
            "Dataset": ["CUSTOMERS", "TRANSACTIONS", "USERS"],
            "Issue Type": ["Missing Values", "Duplicates", "Out of Range"],
            "Count": [45, 128, 8],
            "Severity": ["🟡 Medium", "🟡 Medium", "🟢 Low"]
        })
        st.dataframe(issues_df, width="stretch", hide_index=True)

"""Overview tab component for Testing Dashboard"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class OverviewTab(StreamlitComponent):
    """Component for testing dashboard overview"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Overview tab"""
        st.subheader("Testing Environment")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("🎭 Mock Mode", "Enabled", help="Testing with synthetic data")

        with col2:
            st.metric("🔐 Snowflake", "Not Connected", help="Using mock repositories")

        with col3:
            st.metric("✅ Services Ready", 11, help="All domain services available")

        st.divider()

        st.markdown("""
        ### What is the Testing Dashboard?

        This dashboard provides a **mock testing environment** for developing and testing
        InterLock features without requiring a live Snowflake connection.

        **Use Cases:**
        - 🎭 Generate mock data for testing
        - 🧪 Test individual features with synthetic data
        - 📊 Validate business logic without live database
        - 🏗️ Verify architecture and service registration

        **Key Features:**
        - Mock repositories store data in Streamlit session state
        - All domain services are fully functional
        - Create, read, update operations work with mock data
        - Perfect for CI/CD testing and development
        """)

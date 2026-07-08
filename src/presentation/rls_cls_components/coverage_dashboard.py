"""Coverage Dashboard tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class CoverageDashboardTab(StreamlitComponent):
    """Component for policy coverage dashboard"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Coverage Dashboard tab"""
        st.header("Coverage Dashboard")
        st.write("Monitor policy coverage across your data assets")

        try:
            policy_service = self.container.get("rls_service")
            coverage = policy_service.get_coverage_stats()

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Tables", coverage.total_tables)

            with col2:
                st.metric("Protected Tables", coverage.protected_tables)

            with col3:
                st.metric("Coverage %", f"{coverage.coverage_percentage:.1f}%")

            with col4:
                st.metric("Masking Rules", coverage.masking_rules_count)

            st.markdown("---")

            st.subheader("Unprotected Tables")
            if coverage.unprotected_tables:
                for table in coverage.unprotected_tables:
                    st.write(f"  • {table}")
            else:
                st.success("✅ All tables are protected!")

        except Exception as e:
            st.warning(f"Error loading coverage: {str(e)}")
            logger.exception("Coverage dashboard error")

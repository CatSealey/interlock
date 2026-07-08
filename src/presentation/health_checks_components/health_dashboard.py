"""Health Dashboard tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class HealthDashboardTab(StreamlitComponent):
    """Component for overall health status dashboard"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Health Dashboard tab"""
        st.header("Health Dashboard")
        st.markdown("Overall health status across all checks")

        try:
            health_service = self.container.get("health_check_service")
            health_status = health_service.get_overall_health()

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Overall Score", f"{health_status.overall_score}%")

            with col2:
                st.metric("Dormancy Issues", health_status.dormancy_issues)

            with col3:
                st.metric("Privilege Issues", health_status.privilege_issues)

            with col4:
                st.metric("Network Issues", health_status.network_issues)

            st.markdown("---")
            st.subheader("Recommendations")
            for recommendation in health_status.recommendations:
                st.info(recommendation)

        except Exception as e:
            st.warning(f"Error loading health status: {str(e)}")
            logger.exception("Health dashboard error")

"""Health Dashboard tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class HealthDashboardTab(StreamlitComponent):
    """Component for overall health status dashboard"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Health Dashboard tab"""
        st.markdown("#### Health Dashboard")
        st.markdown("Overall health status across all checks")

        try:
            health_service = self.container.get("health_check_service")
            health_status = health_service.get_overall_health()

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Overall Score", f"{health_status.overall_score}%")

            with col2:
                st.metric("Status", health_status.status.upper())

            with col3:
                st.metric("Dormancy Issues", health_status.dormancy_issues)

            with col4:
                st.metric("Privilege Issues", health_status.privilege_issues)

            st.markdown("---")

            # Health status indicator
            score = health_status.overall_score
            if score >= 80:
                st.success(f"✅ System is healthy (score: {score}%)")
            elif score >= 60:
                st.warning(f"⚠️ System is degraded (score: {score}%)")
            else:
                st.error(f"❌ System is critical (score: {score}%)")

            st.markdown("---")
            st.markdown("#### Recommendations")
            for recommendation in health_status.recommendations:
                st.info(recommendation)

        except AppError as e:
            st.warning(f"Error loading health status: {str(e)}")
            logger.exception("Health dashboard error")

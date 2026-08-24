"""Break-Glass Exceptions tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class BreakGlassExceptionsTab(StreamlitComponent):
    """Component for managing break-glass SoD exceptions"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Break-Glass Exceptions tab"""
        st.markdown("#### Break-Glass Justification & Temporary Vault")
        st.markdown("Request emergency exceptions to SoD violations with approval workflow")

        col1, col2 = st.columns(2)

        with col1:
            self._render_exception_request()

        with col2:
            st.markdown("#### Active Exceptions")
            st.info("Active exceptions will appear here")

    def _render_exception_request(self) -> None:
        """Render exception request form"""
        st.markdown("#### Request Exception")

        user = st.selectbox(
            "User",
            ["Select user..."],
            key="sod_exception_user_select",
        )

        rule = st.selectbox(
            "Conflicting Rule",
            ["Select rule..."],
            key="sod_exception_rule_select",
        )

        justification = st.text_area(
            "Emergency Justification",
            placeholder="Why is this exception needed right now?",
            key="sod_exception_justification_input",
        )

        duration_hours = st.slider(
            "Exception Duration (hours)",
            min_value=1,
            max_value=72,
            value=4,
            key="sod_exception_duration_slider",
        )

        if st.button("🚨 Request Exception", key="sod_request_exception_btn"):
            self._submit_exception_request(user, rule, justification, duration_hours)

    def _submit_exception_request(
            self, user: str, rule: str, justification: str, duration_hours: int) -> None:
        """Submit exception request"""
        try:
            if not all([user, rule, justification]):
                st.error("❌ All fields are required")
                return

            sod_service = self.container.get("sod_service")
            result = sod_service.request_exception(user, rule, justification, duration_hours)

            if result.success:
                st.success("✅ Exception request submitted for approval")
                st.info(f"Will expire in {duration_hours} hours")
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Exception request error")
            st.error(f"❌ Error requesting exception: {str(e)}")

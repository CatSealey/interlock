"""Exception Audit tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ExceptionAuditTab(StreamlitComponent):
    """Component for auditing SoD exceptions"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Exception Audit tab"""
        st.markdown("#### Exception Audit & History")
        st.markdown("Review all SoD exception requests and their status")

        tabs = st.tabs(["Pending Approvals", "Approved", "Expired", "Denied"])

        with tabs[0]:
            self._render_pending()

        with tabs[1]:
            self._render_approved()

        with tabs[2]:
            self._render_expired()

        with tabs[3]:
            self._render_denied()

    def _render_pending(self) -> None:
        """Render pending approvals"""
        st.markdown("#### Pending Approvals")
        st.info("No pending approvals")

    def _render_approved(self) -> None:
        """Render approved exceptions"""
        st.markdown("#### Approved Exceptions")
        st.info("No approved exceptions")

    def _render_expired(self) -> None:
        """Render expired exceptions"""
        st.markdown("#### Expired Exceptions")
        st.info("No expired exceptions")

    def _render_denied(self) -> None:
        """Render denied exceptions"""
        st.markdown("#### Denied Exceptions")
        st.info("No denied exceptions")

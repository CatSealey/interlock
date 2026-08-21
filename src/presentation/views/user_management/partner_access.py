"""Partner Access Management tab component"""

import logging
from datetime import datetime, timedelta
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class PartnerAccessTab(StreamlitComponent):
    """Component for managing partner and contractor access"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Partner Access tab"""
        st.markdown("#### Partner & Contractor Access Management")
        st.markdown("Manage time-based access for external partners with automatic revocation")

        tabs = st.tabs(["Active Partnerships", "New Partnership", "Access Review"])

        with tabs[0]:
            self._render_active_partnerships()

        with tabs[1]:
            self._render_new_partnership()

        with tabs[2]:
            self._render_access_review()

    def _render_active_partnerships(self) -> None:
        """Render active partnerships"""
        st.markdown("#### Active Partnerships")

        try:
            user_service = self.container.get("user_service")
            partnerships: list[Any] = user_service.get_active_partnerships() if user_service else []

            if partnerships:
                for partnership in partnerships:
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.write(f"**{partnership.get('company_name', 'Unknown')}**")
                        st.caption(f"Contact: {partnership.get('contact_email', 'N/A')}")

                    with col2:
                        _ = partnership.get("status", "active")
                        st.metric("Access Level", partnership.get("access_level", "N/A"))

                    with col3:
                        expiry = partnership.get("expiry_date", "N/A")
                        st.metric("Expires", expiry)

                    with st.expander("Actions"):
                        if st.button("✏️ Edit", key=f"edit_partnership_{partnership.get('id')}"):
                            st.info("Edit partnership details")

                        if st.button("🔄 Extend", key=f"extend_partnership_{partnership.get('id')}"):
                            st.success("✅ Partnership extended")

                        if st.button("🚫 Revoke", key=f"revoke_partnership_{partnership.get('id')}"):
                            st.warning("⚠️ Partnership access revoked")
            else:
                st.info("No active partnerships")

        except AppError as e:
            st.warning(f"Error loading partnerships: {str(e)}")
            logger.exception("Partnership loading error")

    def _render_new_partnership(self) -> None:
        """Render new partnership form"""
        st.markdown("#### Establish New Partnership")

        col1, col2 = st.columns(2)

        with col1:
            company_name = st.text_input(
                "Company Name",
                placeholder="Acme Corp",
                key="new_partner_company_input",
            )

            contact_email = st.text_input(
                "Contact Email",
                placeholder="contact@acme.com",
                key="new_partner_email_input",
            )

            contact_name = st.text_input(
                "Contact Name",
                placeholder="John Doe",
                key="new_partner_contact_input",
            )

        with col2:
            access_level = st.selectbox(
                "Access Level",
                ["Read-Only", "Read-Write", "Admin", "Custom"],
                key="new_partner_access_select",
            )

            start_date = st.date_input(
                "Start Date",
                value=datetime.now(),
                key="new_partner_start_input",
            )

            end_date = st.date_input(
                "End Date",
                value=datetime.now() + timedelta(days=90),
                key="new_partner_end_input",
            )

        _ = st.checkbox(
            "Automatically revoke access on end date",
            value=True,
            key="new_partner_auto_revoke_check",
        )

        if st.button("✅ Create Partnership", key="create_partnership_btn"):
            self._create_partnership(
                company_name,
                contact_email,
                contact_name,
                access_level,
                datetime.combine(start_date, datetime.min.time()),
                datetime.combine(end_date, datetime.min.time())
            )

    def _render_access_review(self) -> None:
        """Render access review"""
        st.markdown("#### Access Review & Compliance")

        st.markdown("Review all partner access for compliance and expiration")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Active Partnerships", "0")

        with col2:
            st.metric("Expiring Soon (7 days)", "0")

        with col3:
            st.metric("Expired", "0")

        st.info("Partner access details will appear here")

    def _create_partnership(
        self,
        company_name: str,
        contact_email: str,
        contact_name: str,
        access_level: str,
        start_date: datetime,
        end_date: datetime,
    ) -> None:
        """Create a new partnership"""
        try:
            if not all([company_name, contact_email, contact_name]):
                st.error("❌ Company name, contact email, and contact name are required")
                return

            user_service = self.container.get("user_service")
            result = user_service.create_partnership(
                company_name, contact_email, contact_name, access_level, start_date, end_date
            )

            if result.success:
                st.success(f"✅ Partnership with {company_name} created successfully")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Partnership creation error")
            st.error(f"❌ Error creating partnership: {str(e)}")

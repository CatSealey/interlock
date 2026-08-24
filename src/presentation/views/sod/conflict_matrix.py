"""Conflict Matrix tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.sod.shared import RISK_LEVELS
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class ConflictMatrixTab(StreamlitComponent):
    """Component for defining conflicting role pairs"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Conflict Matrix tab"""
        st.markdown("#### Define Conflicting Role Pairs")

        col1, col2 = st.columns(2)

        with col1:
            self._render_rule_definition()

        with col2:
            st.markdown("#### Existing Conflict Rules")
            st.info("Conflict rules will appear here after creation")

    def _render_rule_definition(self) -> None:
        """Render conflict rule definition form"""
        st.markdown("#### Conflict Rule Definition")

        rule_name = st.text_input(
            "Rule Name",
            placeholder="Database Owner Cannot Audit",
            key="sod_rule_name_input",
        )

        role_a = st.text_input(
            "Role A (First Role)",
            placeholder="DATABASE_OWNER",
            key="sod_role_a_input",
        )

        role_b = st.text_input(
            "Role B (Second Role)",
            placeholder="SECURITY_AUDITOR",
            key="sod_role_b_input",
        )

        risk_level = st.selectbox(
            "Risk Level",
            options=list(RISK_LEVELS.keys()),
            format_func=lambda x: f"{x} - {RISK_LEVELS[x]}",
            key="sod_risk_level_select",
        )

        exception_allowed = st.checkbox(
            "Allow Exceptions",
            value=False,
            help="Can this conflict be temporarily overridden with approval?",
            key="sod_exception_allowed_check",
        )

        description = st.text_area(
            "Business Justification",
            placeholder="Why these roles conflict...",
            key="sod_description_input",
        )

        if st.button("✅ Create Conflict Rule", key="sod_create_rule_btn"):
            self._create_conflict_rule(
                rule_name, role_a, role_b, risk_level, exception_allowed, description)

    def _create_conflict_rule(
        self, rule_name: str, role_a: str, role_b: str, risk_level: str,
        exception_allowed: bool, description: str
    ) -> None:
        """Create conflict rule"""
        try:
            if not all([rule_name, role_a, role_b, description]):
                st.error("❌ All fields are required")
                return

            sod_service = self.container.get("sod_service")
            result = sod_service.create_conflict_rule(
                rule_name, role_a, role_b, risk_level, exception_allowed, description
            )

            if result.success:
                st.success(f"✅ Conflict rule '{rule_name}' created successfully")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Conflict rule creation error")
            st.error(f"❌ Error creating rule: {str(e)}")

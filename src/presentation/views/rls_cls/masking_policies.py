"""Column-Level Security (CLS/Masking) tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.rls_cls.shared import MASKING_STRATEGIES
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class MaskingPoliciesTab(StreamlitComponent):
    """Component for Column-Level Security (CLS) masking policies"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Masking Policies tab"""
        st.markdown("#### Column-Level Security (Masking) Configuration")
        st.write("**Control which COLUMNS users can see** with various masking strategies")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Create Masking Policy")

            masking_policy_name = st.text_input(
                "Policy Name",
                placeholder="credit_card_masking",
                key="cls_policy_name_input",
            )

            database_name = st.text_input(
                "Database Name",
                placeholder="SALES_DB",
                key="cls_database_input",
            )

            column_name = st.text_input(
                "Column Name",
                placeholder="CREDIT_CARD_NUMBER",
                key="cls_column_input",
            )

            masking_strategy = st.selectbox(
                "Masking Strategy",
                options=list(MASKING_STRATEGIES.keys()),
                format_func=lambda x: f"{x} - {MASKING_STRATEGIES[x]}",
                key="cls_strategy_select",
            )

            if st.button("✅ Create Masking Policy", key="cls_create_policy_btn"):
                self._create_masking_policy(
                    masking_policy_name, database_name, column_name, masking_strategy)

        with col2:
            st.markdown("#### Existing Masking Policies")
            st.info("Masking policies will appear here after creation")

    def _create_masking_policy(
            self, policy_name: str, database_name: str,
            column_name: str, strategy: str) -> None:
        """Create masking policy"""
        try:
            if not all([policy_name, database_name, column_name]):
                st.error("❌ All fields are required")
                return

            cls_service = self.container.get("cls_service")
            result = cls_service.create_masking_policy(
                policy_name, database_name, column_name, strategy)

            if result.success:
                st.success(f"✅ Masking policy '{policy_name}' created successfully")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Masking policy creation error")
            st.error(f"❌ Error creating masking policy: {str(e)}")

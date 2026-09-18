"""Row-Level Security (RLS) tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class RowAccessPoliciesTab(StreamlitComponent):
    """Component for Row-Level Security (RLS) configuration"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Row Access Policies tab"""
        st.markdown("#### Row-Level Security (RLS) Configuration")
        st.write("**Control which ROWS users can see** based on their role and data dimension")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Create RLS Policy")
            policy_name = st.text_input(
                "Policy Name",
                placeholder="sales_region_filter",
                key="rls_policy_name_input",
            )

            table_name = st.text_input(
                "Table Name",
                placeholder="SALES_ORDERS",
                key="rls_table_name_input",
            )

            row_filter_logic = st.text_area(
                "Row Filter Logic (SQL Expression)",
                placeholder="CURRENT_ROLE() = 'SALES_MANAGER' AND REGION = CURRENT_USER()",
                key="rls_filter_logic_input",
            )

            if st.button("✅ Create RLS Policy", key="rls_create_policy_btn"):
                self._create_rls_policy(policy_name, table_name, row_filter_logic)

        with col2:
            st.markdown("#### Existing RLS Policies")
            st.info("RLS policies will appear here after creation")

    def _create_rls_policy(self, policy_name: str, table_name: str, row_filter_logic: str) -> None:
        """Create RLS policy"""
        try:
            if not all([policy_name, table_name, row_filter_logic]):
                st.error("❌ All fields are required")
                return

            rls_service = self.container.get("rls_service")
            result = rls_service.create_row_access_policy(policy_name, table_name, row_filter_logic)

            if result.success:
                st.success(f"✅ RLS policy '{policy_name}' created successfully")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("RLS policy creation error")
            st.error(f"❌ Error creating RLS policy: {str(e)}")

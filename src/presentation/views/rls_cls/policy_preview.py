"""Policy Preview tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class PolicyPreviewTab(StreamlitComponent):
    """Component for previewing policies before deployment"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Policy Preview tab"""
        st.markdown("#### Policy Preview & SQL Generation")
        st.write("Review generated SQL before deploying policies")

        st.markdown("#### Generated SQL Statements")

        policy_type = st.radio(
            "Policy Type",
            ["RLS Policies", "Masking Policies", "Tag-Based Rules"],
            key="policy_preview_type_radio",
        )

        if st.button("🔍 Generate SQL", key="policy_preview_generate_btn"):
            self._generate_sql(policy_type)
        else:
            st.info("Click the button above to generate SQL")

    def _generate_sql(self, policy_type: str) -> None:
        """Generate SQL for policies"""
        try:
            policy_service = self.container.get("rls_service")

            sql_statements = policy_service.generate_sql(policy_type)

            if sql_statements:
                for stmt in sql_statements:
                    st.code(stmt, language="sql")

                if st.button("📋 Copy All SQL", key="policy_preview_copy_btn"):
                    st.success("✅ SQL copied to clipboard")
            else:
                st.info("No policies to generate SQL for")

        except AppError as e:
            logger.exception("SQL generation error")
            st.error(f"❌ Error generating SQL: {str(e)}")

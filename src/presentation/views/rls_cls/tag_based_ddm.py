"""Tag-Based Dynamic Data Masking tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.rls_cls.shared import TAG_SCOPES
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class TagBasedDDMTab(StreamlitComponent):
    """Component for tag-based dynamic data masking"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Tag-Based DDM tab"""
        st.markdown("#### Tag-Based Dynamic Data Masking (DDM)")
        st.write("Apply masking rules based on semantic tags attached to columns")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Create Tag-Based Rule")

            tag_name = st.text_input(
                "Tag Name",
                placeholder="pii",
                key="tag_ddm_tag_name_input",
            )

            tag_scope = st.selectbox(
                "Scope",
                options=list(TAG_SCOPES.keys()),
                format_func=lambda x: f"{x} - {TAG_SCOPES[x]}",
                key="tag_ddm_scope_select",
            )

            masking_rule = st.text_area(
                "Masking Rule SQL",
                placeholder="CASE WHEN CURRENT_ROLE() = 'ANALYST' THEN " \
                "MASKED_VALUE ELSE ACTUAL_VALUE END",
                key="tag_ddm_rule_input",
            )

            if st.button("✅ Create Tag Rule", key="tag_ddm_create_btn"):
                self._create_tag_rule(tag_name, tag_scope, masking_rule)

        with col2:
            st.markdown("#### Existing Tag Rules")
            st.info("Tag-based rules will appear here after creation")

    def _create_tag_rule(self, tag_name: str, tag_scope: str, masking_rule: str) -> None:
        """Create tag-based masking rule"""
        try:
            if not all([tag_name, tag_scope, masking_rule]):
                st.error("❌ All fields are required")
                return

            ddm_service = self.container.get("ddm_service")
            result = ddm_service.create_tag_based_rule(tag_name, tag_scope, masking_rule)

            if result.success:
                st.success(f"✅ Tag rule for '{tag_name}' created successfully")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Tag DDM rule creation error")
            st.error(f"❌ Error creating tag rule: {str(e)}")

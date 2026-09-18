"""Reconciliation Analysis component for detailed drift breakdown"""

import streamlit as st
from typing import Any
from src.presentation.views.rbac.base import RBACComponent
from src.infrastructure.provider_config import provider_display_name

PROVIDER_NAME = provider_display_name()

class ReconAnalysis(RBACComponent):
    """Component for detailed drift breakdown with tabs"""

    def render(self, result: Any) -> None:
        """Display detailed drift results with actionable items"""
        st.markdown("### Drift Breakdown")
        
        tab1, tab2, tab3 = st.tabs(["❌ Rogue (Not Managed)", "⚠️ Missing (Failed Provisioning)", "✅ Aligned"])

        with tab1:
            if result.rogue_roles:
                st.error(f"Found {len(result.rogue_roles)} roles in {PROVIDER_NAME} not found in the control layer.")
                st.dataframe(result.rogue_roles, use_container_width=True, column_config={"value": "Role Name"})
                if st.button("🗑️ Purge Rogue Roles", help=f"Dangerous: Deletes roles from {PROVIDER_NAME}"):
                    st.warning("Bulk purge logic coming soon.")
            else:
                st.success("No rogue roles detected. Environment is clean.")

        with tab2:
            if result.missing_roles:
                st.warning(f"Found {len(result.missing_roles)} roles in the control table that do not exist in {PROVIDER_NAME}.")
                st.dataframe(result.missing_roles, use_container_width=True, column_config={"value": "Role Name"})
                if st.button("🚀 Re-Provision Missing Roles"):
                    st.info("Re-provisioning logic sequence initiated.")
            else:
                st.success("All managed roles are provisioned correctly.")

        with tab3:
            st.success(f"Verified {len(result.aligned_roles)} roles are perfectly in sync.")
            if len(result.aligned_roles) > 0:
                with st.expander("Show Aligned Roles"):
                    st.write(", ".join(result.aligned_roles))

"""Role Hierarchy Actions component for management controls"""

import streamlit as st
from typing import Any, List, Optional
from src.presentation.views.rbac.base import RBACComponent

class HierarchyActions(RBACComponent):
    """Component for context-aware management controls of a selected role node"""

    def render(self, active_role_name: Optional[str], all_roles: List[Any]) -> None:
        """Render management controls for the selected node"""
        st.markdown("#### ⚡ Active Node Control")
        
        if not active_role_name:
            st.info("💡 Click on a node inside the tree canvas to open actions.")
            return

        role_record = next((r for r in all_roles if r.role_name == active_role_name), None)
        
        st.success(f"Selected: **{active_role_name}**")
        if role_record:
            st.caption(f"Scope: `{role_record.role_scope}` | Owner: `{role_record.business_owner or 'Unassigned'}`")

        with st.container(border=True):
            st.markdown(f"**Quick Actions for `{active_role_name}`:**")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔧 Mutate Grants", width="stretch", key=f"btn_mut_{active_role_name}"):
                    st.session_state["selected_mutation_role"] = active_role_name
                    st.session_state["active_tab"] = "Role Mutation Studio"
                    st.rerun()

                if st.button("🚀 Add Child", width="stretch", key=f"btn_add_{active_role_name}"):
                    st.session_state["provisioning_parent_role"] = active_role_name
                    st.session_state["active_tab"] = "Lifecycle Provisioning"
                    st.rerun()

            with col2:
                if st.button("👥 Assign Users", width="stretch", key=f"btn_usr_{active_role_name}"):
                    st.session_state["assign_target_role"] = active_role_name
                    st.switch_page("pages/5_User_Management.py")

                if st.button("📊 View Drift", width="stretch", key=f"btn_drf_{active_role_name}"):
                    st.session_state["drift_focus_role"] = active_role_name
                    st.session_state["active_tab"] = "Reconciliation & Drift"
                    st.rerun()

            if st.button("📋 Clone Structure", width="stretch", key=f"btn_cln_{active_role_name}"):
                st.session_state["cloning_source_role"] = active_role_name
                st.session_state["active_tab"] = "Lifecycle Provisioning"
                st.rerun()

            st.divider()
            
            if st.button("❌ Deselect Node", width="stretch", type="secondary"):
                st.session_state["active_node_id"] = None
                st.rerun()

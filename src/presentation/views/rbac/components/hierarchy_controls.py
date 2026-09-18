"""Role Hierarchy Controls component for filtering and searching"""

from typing import Any, Dict, List
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.domain.core.exceptions import AppError

class HierarchyControls(RBACComponent):
    """Component for filter bar and session state management"""

    def initialize_state(self) -> None:
        """Initialize all session state keys for the component"""
        defaults = {
            "role_search_select": "",
            "user_search_select": "",
            "object_search_select": "",
            "active_node_id": None,
            "hierarchy_overlay": "Standard Tree"
        }
        for key, val in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = val

    def render(self, role_names: List[str]) -> Dict[str, Any]:
        """Render the top canvas filter bar"""
        with st.container():
            col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

            with col1:
                search_term = st.selectbox(
                    "📋 Focus on Role",
                    options=[""] + sorted(role_names),
                    format_func=lambda x: x if x else "Select a role...",
                    key="role_search_select",
                    on_change=lambda: self._on_filter_change("role_search_select")
                )

            with col2:
                overlay = st.selectbox(
                    "🎨 Visual Overlay",
                    options=[
                        "Standard Tree",
                        "Drift Overlay",
                        "Activity Heatmap",
                        "Temporary Grants"],
                    key="hierarchy_overlay"
                )

            with col3:
                object_term = st.text_input(
                    "🔍 Search Object Access",
                    placeholder="DB.SCH.TABLE",
                    key="object_search_select",
                    on_change=lambda: self._on_filter_change("object_search_select")
                )

            with col4:
                user_names = []
                try:
                    user_service = self.container.get("user_service")
                    result = user_service.get_all_users()
                    if result.success and result.value:
                        user_names = [u.user_name for u in result.value]
                except AppError:
                    # The user list only populates an optional filter; leaving
                    # it empty degrades the control without breaking the page.
                    pass

                user_term = st.selectbox(
                    "👥 Path for User",
                    options=[""] + sorted(user_names),
                    format_func=lambda x: x if x else "Select a user...",
                    key="user_search_select",
                    on_change=lambda: self._on_filter_change("user_search_select")
                )

        st.divider()
        return {
            "search": search_term or None,
            "user": user_term or None,
            "object": object_term or None,
            "overlay": overlay
        }

    def _on_filter_change(self, key: str) -> None:
        """Handle filter changes by clearing other focus states"""
        if st.session_state.get(key):
            st.session_state["last_triggered_filter"] = key
            self._clear_focused_state()

    def _clear_focused_state(self) -> None:
        """Clear all active focus states except the one currently triggering"""
        triggered_key = st.session_state.get("last_triggered_filter")
        target_keys = [
            "role_search_select",
            "user_search_select",
            "object_search_select",
            "active_node_id"]
        for key in target_keys:
            if key != triggered_key:
                st.session_state[key] = "" if key != "active_node_id" else None

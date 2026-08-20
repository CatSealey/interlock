"""Hierarchy Diagram tab component for interactive visualization and active management"""

import logging
import re
from typing import Any, Dict, List, Set

import streamlit as st

from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.hierarchy_canvas import HierarchyCanvas
from src.presentation.views.rbac.components.hierarchy_controls import HierarchyControls
from src.presentation.views.rbac.components.hierarchy_actions import HierarchyActions
from src.infrastructure.provider_config import provider_display_name

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class HierarchyDiagramTab(RBACComponent):
    """Component for role hierarchy visualization and control plane"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.canvas = HierarchyCanvas(container)
        self.controls = HierarchyControls(container)
        self.actions = HierarchyActions(container)

    def render(self, *args: Any, **kwargs: Any) -> None:
        """Render the Hierarchy Diagram explorer"""
        del args, kwargs

        # 0. Critical State Management: Clear filters
        # before widget instantiation if a node was clicked
        if st.session_state.get("pending_filter_reset"):
            st.session_state["role_search_select"] = ""
            st.session_state["user_search_select"] = ""
            st.session_state["object_search_select"] = ""
            st.session_state["pending_filter_reset"] = False

        st.markdown("#### 🌳 Role Explorer & Control Hub")
        st.caption(
            "Click on any node in the tree to manage its hierarchy, " \
            "mutate permissions, or assign users.")

        self.controls.initialize_state()

        # 1. Sidebar Configuration
        rbac_source = self._render_sidebar_controls()

        # 2. Services
        hierarchy_service = self.container.get("hierarchy_visualization_service")
        reconciliation_service = self.container.get("reconciliation_service")

        # 3. Data Fetching
        tree_nodes, all_roles, role_names = self._fetch_hierarchy_data(
            hierarchy_service, rbac_source)
        if not tree_nodes:
            return

        # 4. Filters & Visual State
        filters = self.controls.render(role_names)
        highlight_set, display_tree = self._calculate_visual_state(
            filters, tree_nodes, hierarchy_service, all_roles
        )

        # 5. Render Canvas & Action Panel
        canvas_col, action_col = st.columns([3, 1.2])
        drift_data = reconciliation_service.check_drift()

        with canvas_col:
            clicked_node = self.canvas.render_canvas(
                display_tree,
                highlight_roles=highlight_set,
                drift_data=drift_data,
                active_overlay=filters["overlay"],
                rbac_source=rbac_source,
                all_roles=all_roles
            )

            if clicked_node:
                self._handle_node_click(clicked_node)

        with action_col:
            active_role = st.session_state.get("active_node_id") or filters["search"]
            self.actions.render(active_role, all_roles)

        self._render_statistics(hierarchy_service)

    def _render_sidebar_controls(self) -> str:
        """Render sidebar discovery controls"""
        with st.sidebar:
            st.divider()
            st.markdown("### 🔍 Discovery Mode")
            discovery_mode = st.radio(
                "Role Source",
                options=["InterLock Control Table", f"Live {PROVIDER_NAME} Environment"],
                index=0,
                help=f"Choose whether to view roles managed by "
                     f"InterLock or every role currently in {PROVIDER_NAME}."
            )

            if st.button("🔄 Force Refresh Visual Explorer", width="stretch"):
                st.session_state["refresh_container"] = True
                st.rerun()

            return "CONTROL" if discovery_mode == "InterLock Control Table" else "SNOWFLAKE"

    def _fetch_hierarchy_data(self, hierarchy_service: Any, source: str) -> tuple:
        """Fetch roles and hierarchy nodes based on source"""
        all_roles = []
        role_names = []
        tree_nodes = []

        try:
            tree_nodes = hierarchy_service.build_hierarchy_tree(rbac_source=source)
        except Exception:
            tree_nodes = hierarchy_service.build_hierarchy_tree()

        if source == "SNOWFLAKE":
            def collect_names(node, names):
                """Return collect names."""
                names.add(node.role_name)
                for child in node.children:
                    collect_names(child, names)

            names_set = set()
            for node in tree_nodes:
                collect_names(node, names_set)
            role_names = sorted(list(names_set))

            managed_result = self.rbac_service.get_all_roles()
            if managed_result.is_success():
                all_roles = managed_result.value or []
        else:
            all_roles_result = self.rbac_service.get_all_roles()
            if not all_roles_result.is_success() or not all_roles_result.value:
                all_roles = []
                role_names = []
            else:
                all_roles = all_roles_result.value
                role_names = [r.role_name for r in all_roles]

        return tree_nodes, all_roles, role_names

    def _calculate_visual_state(
            self, filters: Dict, tree_nodes: List, service: Any, all_roles: List) -> tuple:
        """Determine what roles to highlight and what tree to display"""
        highlight_set: Set[str] = set()
        display_tree = tree_nodes

        if filters["search"]:
            highlight_set = service.get_role_lineage(filters["search"])
            display_tree = service.filter_tree_by_lineage(tree_nodes, highlight_set)
        elif filters["user"]:
            try:
                bindings = self.rbac_service.get_all_role_bindings().value or []
                user_roles = {
                    b.role_name for b in bindings if b.grantee_type == "USER" and
                    b.grantee_name == filters["user"]}
                for role_name in user_roles:
                    highlight_set.update(service.get_role_lineage(role_name))
            except Exception:
                pass
        elif filters["object"]:
            highlight_set = service.find_roles_by_object_access(filters["object"], all_roles)

        return highlight_set, display_tree

    def _handle_node_click(self, clicked_node_raw: str) -> None:
        """Process click event from ECharts canvas"""
        clean_clicked = re.sub(r'[\s]?[👤🗄️📁]$', '', clicked_node_raw).strip()

        if clean_clicked != "roles" and clean_clicked != st.session_state.get("active_node_id"):
            # Set the new active role
            st.session_state["active_node_id"] = clean_clicked

            # Queue filter reset for the START of the next run (to avoid StreamlitAPIException)
            st.session_state["pending_filter_reset"] = True
            st.rerun()

    def _render_statistics(self, hierarchy_service: Any) -> None:
        """Render hierarchy statistics"""
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)
        stats = hierarchy_service.get_hierarchy_stats()

        with col1:
            st.metric("Total Roles", stats.get("total_roles", 0))
        with col2:
            st.metric("Root Roles", stats.get("root_roles", 0))
        with col3:
            st.metric("Max Depth", stats.get("max_depth", 0))
        with col4:
            st.metric("Avg Depth", f"{stats.get('avg_depth', 0):.1f}")

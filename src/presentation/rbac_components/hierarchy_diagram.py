"""Hierarchy Diagram tab component for interactive visualization"""

import logging
from typing import Any, Dict, List, Optional, Set

import streamlit as st

from src.domain.rbac.hierarchy_visualization import HierarchyNode
from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class HierarchyDiagramTab(StreamlitComponent):
    """Component for interactive role hierarchy visualization using ECharts"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Hierarchy Diagram tab"""
        st.header("🌳 Role Hierarchy Explorer")
        st.caption("Click on nodes to collapse/expand. Use filters below to focus on specific areas.")

        rbac_service = self.container.get("rbac_service")
        hierarchy_service = self.container.get("hierarchy_visualization_service")

        all_roles_result = rbac_service.get_all_roles()
        if not all_roles_result.is_success() or not all_roles_result.value:
            st.info("No roles created yet. Create roles in the Lifecycle Provisioning tab to visualize them.")
            return

        all_roles = all_roles_result.value
        tree_nodes = hierarchy_service.build_hierarchy_tree()

        if not tree_nodes:
            st.warning("No hierarchy structure found. Create roles with parent-child relationships.")
            return

        # Render filters
        with st.container():
            st.subheader("Search & Filter")
            role_names = [r.role_name for r in all_roles]

            # Get all users from user service
            user_names = []
            try:
                user_service = self.container.get("user_service")
                result = user_service.get_all_users()

                if result.success and result.value:
                    user_names = [u.user_name for u in result.value]
                else:
                    user_names = []
                    if result.errors:
                        st.caption(f"Errors: {', '.join(result.errors)}")
            except Exception as e:
                st.caption(f"❌ Error loading users: {str(e)}")
                logger.exception("Error loading users")

            # Initialize session state for mutual exclusion
            if "role_search_select" not in st.session_state:
                st.session_state["role_search_select"] = ""
            if "user_search_select" not in st.session_state:
                st.session_state["user_search_select"] = ""

            def on_role_change() -> None:
                """Clear user selection when role is selected"""
                if st.session_state.get("role_search_select"):
                    st.session_state["user_search_select"] = ""

            def on_user_change() -> None:
                """Clear role selection when user is selected"""
                if st.session_state.get("user_search_select"):
                    st.session_state["role_search_select"] = ""

            col1, col2 = st.columns(2)

            with col1:
                if role_names:
                    st.selectbox(
                        "📋 Roles",
                        options=[""] + sorted(role_names),
                        format_func=lambda x: x if x else "Select a role...",
                        key="role_search_select",
                        on_change=on_role_change,
                    )
                else:
                    st.info("No roles available")

            with col2:
                if user_names:
                    st.selectbox(
                        "👥 Users",
                        options=[""] + sorted(user_names),
                        format_func=lambda x: x if x else "Select a user...",
                        key="user_search_select",
                        on_change=on_user_change,
                    )
                else:
                    st.info("No users available")

            search_term = st.session_state.get("role_search_select") or None
            user_term = st.session_state.get("user_search_select") or None

        st.divider()

        # Determine which tree to display
        highlight_set: Optional[Set[str]] = None
        display_tree = tree_nodes

        if search_term:
            # Show full tree but highlight roles matching the role search
            results = hierarchy_service.search_hierarchy(search_term)
            highlight_set = {r["name"] for r in results}

        elif user_term:
            # Find all roles assigned to the user and their inheritance chain
            try:
                rbac_service = self.container.get("rbac_service")

                # Get all role bindings and find those assigned to this user
                all_bindings_result = rbac_service.get_all_role_bindings()
                all_bindings = all_bindings_result.value if all_bindings_result.is_success() else []
                user_direct_roles = set()
                user_all_roles = set()  # Direct + inherited

                for binding in all_bindings or []:
                    # Check if this binding is for the searched user
                    if binding.grantee_type == "USER" and binding.grantee_name == user_term:
                        user_direct_roles.add(binding.role_name)

                # Get inheritance chain for each directly assigned role
                for role_name in user_direct_roles:
                    family = hierarchy_service.get_role_family(role_name)
                    user_all_roles.add(role_name)
                    user_all_roles.update(a["name"] for a in family.get("ancestors", []))

                highlight_set = user_all_roles if user_all_roles else None
            except Exception as e:
                st.warning(f"Could not load user roles: {str(e)}")

        self._render_echarts_visualization(display_tree, highlight_roles=highlight_set)
        self._render_statistics(hierarchy_service)
        self._render_legend()

    def _render_echarts_visualization(self, tree_nodes: List[HierarchyNode], highlight_roles: Optional[Set[str]] = None) -> None:
        """Render the ECharts visualization"""
        try:
            from streamlit_echarts import st_echarts

            if not tree_nodes:
                st.info("No role hierarchy to display")
                return

            rbac_data: Dict[str, Any] = self._build_echarts_data(tree_nodes, highlight_roles)
            echarts_options: Dict[str, Any] = self._build_echarts_options(rbac_data)

            st_echarts(options=echarts_options, height="700px")

        except ImportError:
            st.error("📦 streamlit-echarts not installed. Install with: `pip install streamlit-echarts`")
        except Exception as e:
            st.error(f"❌ Error rendering hierarchy: {str(e)}")
            logger.exception("Hierarchy visualization error")

    def _build_echarts_data(self, tree_nodes: List[HierarchyNode], highlight_roles: Optional[Set[str]] = None) -> Dict[str, Any]:
        """Build ECharts data structure from hierarchy nodes"""
        if len(tree_nodes) == 1:
            return self._convert_node_to_echarts(tree_nodes[0], highlight_roles)

        # Multiple roots - render as flat siblings without synthetic parent
        # Create data array directly for the tree series
        return {
            "name": "roles",
            "children": [self._convert_node_to_echarts(root, highlight_roles) for root in tree_nodes],
            "itemStyle": {"color": "transparent", "borderWidth": 0},
            "label": {"show": False},
        }

    def _has_highlighted_descendant(self, node: HierarchyNode, highlight_roles: Set[str]) -> bool:
        """Check if a node or any of its descendants are highlighted"""
        if node.role_name in highlight_roles:
            return True
        return any(self._has_highlighted_descendant(child, highlight_roles) for child in node.children)

    def _convert_node_to_echarts(self, node: HierarchyNode, highlight_roles: Optional[Set[str]] = None) -> Dict[str, Any]:
        """Convert HierarchyNode to ECharts format with dynamic colors"""
        # Check if this node should be highlighted
        is_highlighted = highlight_roles and node.role_name in highlight_roles

        if is_highlighted:
            color = "#FFB81C"  # Gold/yellow for highlighted roles
        elif node.is_root:
            color = "#0d304d"  # Deep navy for root roles
        elif len(node.children) > 0:
            color = "#2792a1"  # Teal for parent roles
        else:
            color = "#5db5c8"  # Light teal for leaf roles

        scope_icon = {"ACCOUNT": "👤", "DATABASE": "🗄️", "SCHEMA": "📁"}.get(node.role_scope, "")

        node_data: Dict[str, Any] = {
            "name": f"{node.role_name} {scope_icon}",
            "itemStyle": {"color": "#ffffff", "borderColor": color, "borderWidth": 3 if is_highlighted else 2.5},
        }

        if node.children:
            # When searching, only include children that are highlighted or have highlighted descendants
            if highlight_roles:
                filtered_children = [
                    self._convert_node_to_echarts(child, highlight_roles)
                    for child in node.children
                    if self._has_highlighted_descendant(child, highlight_roles)
                ]
                if filtered_children:
                    node_data["children"] = filtered_children
            else:
                node_data["children"] = [self._convert_node_to_echarts(child, highlight_roles) for child in node.children]

        return node_data

    def _build_echarts_options(self, rbac_data: Dict[str, Any]) -> Dict[str, Any]:
        """Build complete ECharts configuration options"""
        return {
            "backgroundColor": "transparent",
            "tooltip": {
                "trigger": "item",
                "triggerOn": "mousemove",
                "backgroundColor": "rgba(13, 48, 77, 0.95)",
                "borderColor": "#2792a1",
                "textStyle": {"color": "#fff", "fontSize": 12},
                "padding": [10, 12],
            },
            "series": [
                {
                    "type": "tree",
                    "data": [rbac_data],
                    "top": "3%",
                    "left": "8%",
                    "bottom": "3%",
                    "right": "8%",
                    "symbol": "rect",
                    "symbolSize": [200, 60],
                    "edgeShape": "curve",
                    "orient": "TB",
                    "roam": True,
                    "label": {
                        "position": "inside",
                        "verticalAlign": "middle",
                        "align": "center",
                        "fontSize": 12,
                        "fontWeight": 600,
                        "color": "#0d304d",
                        "fontFamily": "Monaco, 'Courier New', monospace",
                        "overflow": "truncate",
                    },
                    "itemStyle": {"borderWidth": 2.5, "borderRadius": 8, "shadowColor": "rgba(0, 0, 0, 0.15)", "shadowBlur": 6, "shadowOffsetY": 2},
                    "lineStyle": {"color": "#64748b", "width": 2, "opacity": 0.6, "curveness": 0.5},
                    "expandAndCollapse": True,
                    "animationDuration": 750,
                    "animationDurationUpdate": 750,
                    "animationEasing": "cubic",
                }
            ],
        }

    def _render_statistics(self, hierarchy_service: Any) -> None:
        """Render hierarchy statistics below the visualization"""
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

    def _render_legend(self) -> None:
        """Render the node color legend"""
        st.markdown("**Node Colors**:")
        leg_col1, leg_col2, leg_col3 = st.columns(3)

        with leg_col1:
            st.markdown("🔵 <span style='color:#1F77B4; font-weight:bold;'>Blue</span> — Root roles (top-level)", unsafe_allow_html=True)

        with leg_col2:
            st.markdown("🟠 <span style='color:#FF7F0E; font-weight:bold;'>Orange</span> — Parent roles (have children)", unsafe_allow_html=True)

        with leg_col3:
            st.markdown("🟢 <span style='color:#2CA02C; font-weight:bold;'>Green</span> — Leaf roles (end nodes)", unsafe_allow_html=True)


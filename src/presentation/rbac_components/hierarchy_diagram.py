"""Hierarchy Diagram tab component for interactive visualization"""

import logging
from typing import Any, Dict, List

import pandas as pd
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
        st.caption("Click on nodes with blue halos to collapse or drill down into sub-roles.")

        rbac_service = self.container.get("rbac_service")
        hierarchy_service = self.container.get("hierarchy_visualization_service")

        all_roles = rbac_service.get_all_roles()
        if not all_roles:
            st.info("No roles created yet. Create roles in the Lifecycle Provisioning tab to visualize them.")
            return

        tree_nodes = hierarchy_service.build_hierarchy_tree()
        self._render_debug_info(all_roles, tree_nodes)

        if tree_nodes:
            self._render_echarts_visualization(tree_nodes, hierarchy_service)
        else:
            st.warning("No hierarchy structure found. Create roles with parent-child relationships.")

    def _render_debug_info(self, all_roles: List[Any], tree_nodes: List[HierarchyNode]) -> None:
        """Render debug information about the role hierarchy"""
        with st.expander("🔍 Debug Info - Role Hierarchy Data", expanded=False):
            st.write(f"Total roles found: {len(all_roles)}")
            debug_data: List[Dict[str, Any]] = [
                {"Role": role.role_name, "Parent": role.parent_role_name or "(root)", "Scope": role.role_scope}
                for role in all_roles
            ]
            debug_df: pd.DataFrame = pd.DataFrame(debug_data)
            st.dataframe(debug_df, use_container_width=True, hide_index=True)  
            st.write(f"Root nodes in tree: {len(tree_nodes)}")
            for node in tree_nodes:
                st.write(f"  - {node.role_name} with {len(node.children)} direct children")

    def _render_echarts_visualization(self, tree_nodes: List[HierarchyNode], hierarchy_service: Any) -> None:
        """Render the ECharts visualization"""
        try:
            from streamlit_echarts import st_echarts

            rbac_data: Dict[str, Any] = self._build_echarts_data(tree_nodes)
            echarts_options: Dict[str, Any] = self._build_echarts_options(rbac_data)

            st_echarts(options=echarts_options, height="700px")  

            self._render_statistics(hierarchy_service)
            self._render_legend()

        except ImportError:
            st.error("📦 streamlit-echarts not installed. Install with: `pip install streamlit-echarts`")
        except Exception as e:
            st.error(f"❌ Error rendering hierarchy: {str(e)}")
            logger.exception("Hierarchy visualization error")

    def _build_echarts_data(self, tree_nodes: List[HierarchyNode]) -> Dict[str, Any]:
        """Build ECharts data structure from hierarchy nodes"""
        if len(tree_nodes) == 1:
            return self._convert_node_to_echarts(tree_nodes[0])

        # Multiple roots - create a virtual parent
        return {
            "name": "RBAC Hierarchy",
            "itemStyle": {"color": "#1a5a6a"},
            "children": [self._convert_node_to_echarts(root) for root in tree_nodes],
        }

    def _convert_node_to_echarts(self, node: HierarchyNode) -> Dict[str, Any]:
        """Convert HierarchyNode to ECharts format with dynamic colors"""
        if node.is_root:
            color = "#0d304d"  # Deep navy for root roles
        elif len(node.children) > 0:
            color = "#2792a1"  # Teal for parent roles
        else:
            color = "#5db5c8"  # Light teal for leaf roles

        scope_icon = {"ACCOUNT": "👤", "DATABASE": "🗄️", "SCHEMA": "📁"}.get(node.role_scope, "")

        node_data: Dict[str, Any] = {
            "name": f"{node.role_name} {scope_icon}",
            "itemStyle": {"color": "#ffffff", "borderColor": color},
        }

        if node.children:
            node_data["children"] = [self._convert_node_to_echarts(child) for child in node.children]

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

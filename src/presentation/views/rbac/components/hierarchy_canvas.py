"""Role Hierarchy Canvas component for ECharts visualization"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Union
import logging
import streamlit as st
from src.domain.rbac.hierarchy_visualization import HierarchyNode
from src.presentation.views.rbac.base import RBACComponent

logger = logging.getLogger(__name__)

class HierarchyCanvas(RBACComponent):
    """Component for rendering the ECharts tree structure"""

    # Color Constants
    COLOR_ROOT = "#0d304d"
    COLOR_PARENT = "#2792a1"
    COLOR_LEAF = "#5db5c8"
    COLOR_ACTIVE = "#FF5722"
    COLOR_MATCH = "#FFB81C"
    COLOR_ROGUE = "#e67e22"
    COLOR_SYSTEM = "#7f8c8d"
    COLOR_MANAGED = "#3498db"

    # Overlay Colors
    COLOR_DRIFT_MISSING = "#F44336"
    COLOR_DRIFT_ALIGNED = "#4CAF50"
    COLOR_DRIFT_UNKNOWN = "#9E9E9E"
    COLOR_HEATMAP_STALE = "#64748b"
    COLOR_HEATMAP_LOW = "#93c5fd"
    COLOR_HEATMAP_MED = "#60a5fa"
    COLOR_HEATMAP_HIGH = "#1d4ed8"

    def render(self, *args: Any, **kwargs: Any) -> Optional[str]:
        """Render the hierarchy canvas through the component contract."""
        return self.render_canvas(*args, **kwargs)

    def render_canvas(
        self,
        tree_nodes: List[HierarchyNode],
        highlight_roles: Optional[Set[str]] = None,
        drift_data: Any = None,
        active_overlay: str = "Standard Tree",
        rbac_source: str = "CONTROL",
        all_roles: Optional[List[Any]] = None
    ) -> Optional[str]:
        """Render the ECharts visualization and return clicked node"""
        self._render_legend(rbac_source)

        node_status_color_func = self._get_status_color_func(rbac_source, all_roles)

        try:
            # Deferred deliberately: importing streamlit_echarts registers a
            # Streamlit component as an import side effect, which raises unless a
            # script run context exists. At module scope it makes this package
            # unimportable outside a live Streamlit session (and breaks test
            # collection). Keep it inside the render call.
            # pylint: disable-next=import-outside-toplevel
            from streamlit_echarts import st_echarts

            if not tree_nodes:
                st.info("No role hierarchy to display")
                return None

            rbac_data = self._build_echarts_data(
                tree_nodes,
                highlight_roles,
                drift_data,
                active_overlay,
                node_status_color_func
            )
            echarts_options = self._build_echarts_options(rbac_data)

            events: Dict[str, Union[str, Path]] = {
                "click": "function(params) { return params.name; }"
            }

            return st_echarts(
                options=echarts_options,
                events=events,
                height="700px",
                key="interactive_hierarchy_canvas"
            )
        except (ImportError, RuntimeError, ValueError) as error:
            logger.error("Error rendering hierarchy: %s", error)
            return None

    def _render_legend(self, rbac_source: str) -> None:
        """Execute the render legend operation."""
        items = [
            (self.COLOR_MATCH, "Gold — Search Match"),
            (self.COLOR_ACTIVE, "Coral — Active Selection")
        ]

        if rbac_source == "SNOWFLAKE":
            items.insert(0, (self.COLOR_SYSTEM, "Grey — System Roles"))
            items.insert(1, (self.COLOR_MANAGED, "Blue — InterLock Managed"))
            items.insert(2, (self.COLOR_ROGUE, "Orange — Rogue Roles"))
        else:
            items.insert(0, (self.COLOR_ROOT, "Navy — Root (top)"))
            items.insert(1, (self.COLOR_PARENT, "Teal — Parent"))

        badges = "".join([
            '<div style="display: flex; align-items: center; gap: 10px; '
            'margin-bottom: 6px;"><span style="display: inline-block; width: 12px; '
            f'height: 12px; background-color: {c}; border-radius: 3px; '
            'border: 1px solid rgba(0,0,0,0.15); flex-shrink: 0;"></span>'
            '<span style="font-weight: 600; color: #475569; font-size: 11px;">'
            f'{t}</span></div>'
            for c, t in items
        ])

        panel_style = (
            "position: absolute; top: 15px; left: 15px; z-index: 1000; "
            "background-color: rgba(255, 255, 255, 0.9); backdrop-filter: blur(4px); "
            "border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px 12px; "
            "max-width: 250px; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08); "
            "pointer-events: none;"
        )
        title_style = (
            "font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; "
            "color: #94a3b8; font-weight: 700; margin-bottom: 6px;"
        )
        st.markdown(
            f'<div style="{panel_style}">'
            f'<div style="{title_style}">Canvas Legend</div>'
            f'{badges}</div>',
            unsafe_allow_html=True,
        )

    def _get_status_color_func(self, source: str, all_roles: Optional[List[Any]]) -> Optional[Any]:
        """Execute the get status color func operation."""
        if source != "SNOWFLAKE":
            return None
        system_roles = {
            "ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC", "ORGADMIN"}
        control_roles = {r.role_name for r in all_roles} if all_roles else set()
        return lambda name: self.COLOR_SYSTEM if name.upper() in system_roles else (
            self.COLOR_MANAGED if name in control_roles else self.COLOR_ROGUE)

    def _build_echarts_data(self, tree_nodes, highlight_roles, drift_data, overlay, color_func):
        """Execute the build echarts data operation."""
        if len(tree_nodes) == 1:
            return self._convert_node_to_echarts(
                tree_nodes[0], highlight_roles, drift_data, overlay, color_func)

        # Multiple roots detected - provide a clean virtual grouping
        return {
            "name": "Live Environment",
            "symbol": "none",
            "symbolSize": 0,
            "children": [self._convert_node_to_echarts(
                root, highlight_roles, drift_data, overlay, color_func) for root in tree_nodes],
            "itemStyle": {"color": "transparent", "borderWidth": 0},
            "lineStyle": {"color": "transparent", "width": 0},
            "label": {"show": False},
        }

    def _convert_node_to_echarts(self, node, highlight_roles, drift_data, overlay, color_func):
        """Execute the convert node to echarts operation."""
        is_focused = highlight_roles and node.role_name in highlight_roles
        is_actively_clicked = st.session_state.get("active_node_id") == node.role_name

        color = self.COLOR_LEAF
        if color_func:
            color = color_func(node.role_name)
        elif node.is_root:
            color = self.COLOR_ROOT
        elif node.children:
            color = self.COLOR_PARENT

        # Overlays
        if overlay == "Drift Overlay" and drift_data:
            if node.role_name in drift_data.missing_roles:
                color = self.COLOR_DRIFT_MISSING
            elif node.role_name in drift_data.aligned_roles:
                color = self.COLOR_DRIFT_ALIGNED
            else:
                color = self.COLOR_DRIFT_UNKNOWN
        elif overlay == "Activity Heatmap":
            age_days = getattr(node, "last_query_execution_age_days", None)
            if age_days is None:
                color = self.COLOR_HEATMAP_STALE
            elif age_days >= 90:
                color = self.COLOR_HEATMAP_STALE
            elif age_days >= 30:
                color = self.COLOR_HEATMAP_LOW
            elif age_days >= 7:
                color = self.COLOR_HEATMAP_MED
            else:
                color = self.COLOR_HEATMAP_HIGH
        elif overlay == "Temporary Grants" and any(
            p in node.role_name.upper() for p in ["TMP", "TEMP", "DEMO"]):
            color = self.COLOR_MATCH

        if is_actively_clicked:
            color = self.COLOR_ACTIVE
        elif is_focused:
            color = self.COLOR_MATCH

        icon = {"ACCOUNT": "👤", "DATABASE": "🗄️", "SCHEMA": "📁", "SYSTEM": "⚙️"}.get(
            node.role_scope, "")
        label = f"{node.role_name} {icon}".strip()

        data = {
            "name": label,
            "symbol": "roundRect",
            "symbolSize": [max(100, len(label) * 8.5), 36],
            "itemStyle": {
                "color": "#ffffff",
                "borderColor": color,
                "borderWidth": 5.0 if is_actively_clicked else (3.5 if is_focused else 2.0),
                "borderRadius": 20
            },
            "lineStyle": {"color": "transparent", "width": 0} if node.is_root else {},
            "label": {"color": color, "fontWeight": "bold" if (
                is_focused or is_actively_clicked) else "normal"}
        }

        if node.children:
            children = node.children
            if highlight_roles:
                children = [c for c in node.children if self._has_highlighted_descendant(
                    c, highlight_roles)]
            data["children"] = [self._convert_node_to_echarts(
                c, highlight_roles, drift_data, overlay, color_func) for c in children]
        return data

    def _has_highlighted_descendant(self, node, highlight_roles):
        """Execute the has highlighted descendant operation."""
        return node.role_name in highlight_roles or any(
            self._has_highlighted_descendant(c, highlight_roles) for c in node.children)

    def _build_echarts_options(self, rbac_data):
        """Execute the build echarts options operation."""
        return {
            "backgroundColor": "transparent",
            "tooltip": {
                "trigger": "item", "backgroundColor": "rgba(13, 48, 77, 0.95)", "textStyle": {
                    "color": "#fff"}},
            "series": [{
                "type": "tree", "data": [
                    rbac_data], "top": "5%", "left": "8%", "bottom": "5%", "right": "8%",
                "edgeShape": "curve", "orient": "TB", "roam": True, "initialTreeDepth": -1,
                "symbolSize": [160, 34], "label": {
                    "position": "inside", "fontSize": 11, "fontWeight": 600},
                "lineStyle": {"color": "#cbd5e1", "width": 2, "curveness": 0.4}
            }]
        }

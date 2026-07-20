"""Hierarchy Diagram tab component for interactive visualization and active management"""

import logging
import re
from typing import Any, Dict, List, Optional, Set

import streamlit as st

from src.domain.rbac.hierarchy_visualization import HierarchyNode
from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class HierarchyDiagramTab(StreamlitComponent):
    """Component for highly interactive, polished role hierarchy visualization using ECharts"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Hierarchy Diagram active control plane"""
        st.markdown("#### 🌳 Role Explorer & Control Hub")
        st.caption("Click on any node in the tree to manage its hierarchy, mutate permissions, or assign users.")

        # Source Selection Toggle
        with st.sidebar:
            st.divider()
            st.markdown("### 🔍 Discovery Mode")
            discovery_mode = st.radio(
                "Role Source",
                options=["InterLock Control Table", "Live Snowflake Environment"],
                index=0,
                help="Choose whether to view roles managed by InterLock or every role currently in Snowflake."
            )
            rbac_source = "CONTROL" if discovery_mode == "InterLock Control Table" else "SNOWFLAKE"
            
            if st.button("🔄 Force Refresh Visual Explorer", use_container_width=True):
                st.session_state["refresh_container"] = True
                st.rerun()

        rbac_service = self.container.get("rbac_service")
        hierarchy_service = self.container.get("hierarchy_visualization_service")

        # Fetch Data based on source
        all_roles = []
        if rbac_source == "SNOWFLAKE":
            # Using the new Live Discovery logic
            try:
                tree_nodes = hierarchy_service.build_hierarchy_tree(rbac_source="SNOWFLAKE")
            except TypeError:
                # Fallback for when st.session_state holds an old version of the service instance
                tree_nodes = hierarchy_service.build_hierarchy_tree()
                st.warning("🔄 Service update detected. Please restart the app or clear browser cache if Discovery Mode is not working.")
            
            # For the filter dropdown, we need the names
            all_role_names = []
            def collect_names(node):
                all_role_names.append(node.role_name)
                for c in node.children: collect_names(c)
            for n in tree_nodes: collect_names(n)
            role_names = sorted(list(set(all_role_names)))
            
            # Fetch managed roles for color coding
            managed_result = rbac_service.get_all_roles()
            if managed_result.is_success():
                all_roles = managed_result.value or []
        else:
            all_roles_result = rbac_service.get_all_roles()
            if not all_roles_result.is_success() or not all_roles_result.value:
                st.info("No roles created yet. Create roles in the Lifecycle Provisioning tab to visualize them.")
                return
            all_roles = all_roles_result.value
            role_names = [r.role_name for r in all_roles]
            try:
                tree_nodes = hierarchy_service.build_hierarchy_tree(rbac_source="CONTROL")
            except TypeError:
                tree_nodes = hierarchy_service.build_hierarchy_tree()

        if not tree_nodes:
            st.warning("No hierarchy structure found. Create roles with parent-child relationships.")
            return

        # Initialize Session State Keys for Interactive Actions
        if "role_search_select" not in st.session_state:
            st.session_state["role_search_select"] = ""
        if "user_search_select" not in st.session_state:
            st.session_state["user_search_select"] = ""
        if "object_search_select" not in st.session_state:
            st.session_state["object_search_select"] = ""
        if "active_node_id" not in st.session_state:
            st.session_state["active_node_id"] = None
        if "hierarchy_overlay" not in st.session_state:
            st.session_state["hierarchy_overlay"] = "Standard Tree"

        # Fetch Drift Data for Overlays
        reconciliation_service = self.container.get("reconciliation_service")
        drift_data = reconciliation_service.check_drift()

        # Define category colors for highlighting
        SYSTEM_ROLES = {"ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC", "ORGADMIN"}
        
        CONTROL_ROLES = set(r.role_name for r in all_roles)
        
        status_func = None
        if rbac_source == "SNOWFLAKE":
            def get_node_status_color(role_name: str) -> str:
                """Determine node color based on classification"""
                if role_name.upper() in SYSTEM_ROLES:
                    return "#7f8c8d"  # Grey for System Roles
                if role_name in CONTROL_ROLES:
                    return "#3498db"  # blue for InterLock Roles
                return "#e67e22"      # Orange for Rogue Roles
            status_func = get_node_status_color

        # Render Canvas Filter Bar
        with st.container():
            col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
            
            # Use pre-calculated role_names from render() scope
            # role_names = [r.role_name for r in all_roles] # Removed

            def on_role_change() -> None:
                if st.session_state.get("role_search_select"):
                    st.session_state["user_search_select"] = ""
                    st.session_state["object_search_select"] = ""
                    st.session_state["active_node_id"] = None

            def on_user_change() -> None:
                if st.session_state.get("user_search_select"):
                    st.session_state["role_search_select"] = ""
                    st.session_state["object_search_select"] = ""
                    st.session_state["active_node_id"] = None

            def on_object_change() -> None:
                if st.session_state.get("object_search_select"):
                    st.session_state["role_search_select"] = ""
                    st.session_state["user_search_select"] = ""
                    st.session_state["active_node_id"] = None

            with col1:
                st.selectbox(
                    "📋 Focus on Role",
                    options=[""] + sorted(role_names),
                    format_func=lambda x: x if x else "Select a role...",
                    key="role_search_select",
                    on_change=on_role_change,
                    help="Isolate direct ancestry and descendants for a specific role."
                )
            
            with col2:
                st.selectbox(
                    "🎨 Visual Overlay",
                    options=["Standard Tree", "Drift Overlay", "Activity Heatmap", "Temporary Grants"],
                    key="hierarchy_overlay",
                    help="Apply color-coded health overlays to the hierarchy diagram."
                )

            with col3:
                st.text_input(
                    "🔍 Search Object Access",
                    placeholder="DB.SCH.TABLE",
                    key="object_search_select",
                    on_change=on_object_change,
                    help="Highlight all roles that have privileges on a specific Snowflake object."
                )

            with col4:
                user_names = []
                try:
                    user_service = self.container.get("user_service")
                    result = user_service.get_all_users()
                    if result.success and result.value:
                        user_names = [u.user_name for u in result.value]
                except Exception:
                    pass

                st.selectbox(
                    "👥 Path for User",
                    options=[""] + sorted(user_names),
                    format_func=lambda x: x if x else "Select a user...",
                    key="user_search_select",
                    on_change=on_user_change,
                    help="Trace all roles assigned to this user and their parent hierarchy."
                )

            search_term = st.session_state.get("role_search_select") or None
            user_term = st.session_state.get("user_search_select") or None
            object_term = st.session_state.get("object_search_select") or None
            active_overlay = st.session_state.get("hierarchy_overlay") or "Standard Tree"

        st.divider()

        # Determine highlight sets and filter display tree
        highlight_set: Set[str] = set()
        display_tree = tree_nodes

        if search_term:
            # isolate ONLY direct lineage
            if hasattr(hierarchy_service, "get_role_lineage"):
                lineage = hierarchy_service.get_role_lineage(search_term)
            else:
                # Fallback if service doesn't have the method yet
                lineage = {search_term}
            
            highlight_set.update(lineage)
            
            # Recursive filter to keep only lineage nodes in the display tree
            def filter_tree(nodes: List[HierarchyNode]) -> List[HierarchyNode]:
                filtered = []
                for node in nodes:
                    if node.role_name in lineage:
                        # Clone node but with filtered children
                        new_node = HierarchyNode(
                            role_name=node.role_name,
                            role_scope=node.role_scope,
                            description=node.description,
                            owner=node.owner,
                            depth=node.depth,
                            is_root=node.is_root
                        )
                        new_node.children = filter_tree(node.children)
                        filtered.append(new_node)
                    else:
                        # Check if any descendants are in lineage
                        children_lineage = filter_tree(node.children)
                        if children_lineage:
                            new_node = HierarchyNode(
                                role_name=node.role_name,
                                role_scope=node.role_scope,
                                description=node.description,
                                owner=node.owner,
                                depth=node.depth,
                                is_root=node.is_root
                            )
                            new_node.children = children_lineage
                            filtered.append(new_node)
                return filtered
            
            display_tree = filter_tree(tree_nodes)
            if not display_tree:
                display_tree = tree_nodes

        elif user_term:
            try:
                all_bindings_result = rbac_service.get_all_role_bindings()
                all_bindings = all_bindings_result.value if all_bindings_result.is_success() else []
                user_direct_roles = {b.role_name for b in all_bindings if b.grantee_type == "USER" and b.grantee_name == user_term}
                for role_name in user_direct_roles:
                    family = hierarchy_service.get_role_family(role_name)
                    highlight_set.add(role_name)
                    highlight_set.update(a["name"] for a in family.get("ancestors", []))
            except Exception as e:
                st.warning(f"Could not load user roles: {str(e)}")

        elif object_term:
            # Search roles by hypothetical privilege or name match
            try:
                # Mock logic: find roles that contain part of the object name
                # or have a scope matching the object level
                parts = object_term.upper().split('.')
                
                # Ensure we have roles to check
                roles_to_check = all_roles
                if not roles_to_check and role_names:
                    from src.domain.rbac.contracts import RoleDefinitionDTO
                    roles_to_check = [RoleDefinitionDTO(role_name=n, role_scope="ACCOUNT") for n in role_names]

                for role in roles_to_check:
                    # If role contains any part of the object name (e.g. database name)
                    if any(p in role.role_name.upper() for p in parts if len(p) > 2):
                        highlight_set.add(role.role_name)
                
                if highlight_set:
                    st.toast(f"Found {len(highlight_set)} roles with potential access to `{object_term}`")
                else:
                    st.warning(f"No roles found with obvious access to `{object_term}`")
            except Exception:
                pass

        # Create Layout: Left is ECharts visual canvas, Right is our action command center
        canvas_col, action_col = st.columns([3, 1.2])

        with canvas_col:
            # 1. Render the Legend FIRST (this floats top-left and pulls the chart up)
            self._render_legend(rbac_source=rbac_source)

            # Render ECharts canvas with interactive selection capture
            clicked_node_raw = self._render_echarts_visualization(
                tree_nodes, 
                highlight_roles=highlight_set if highlight_set else None,
                drift_data=drift_data,
                active_overlay=active_overlay,
                node_status_color_func=status_func
            )
            
            # If user clicked on a node, save it to the session state and refresh
            if clicked_node_raw:
                # Sanitize the clicked emoji elements (e.g. "ANALYST 👥" -> "ANALYST")
                clean_clicked = re.sub(r'[\s]?[👤🗄️📁]$', '', clicked_node_raw).strip()
                if clean_clicked != "roles" and clean_clicked != st.session_state["active_node_id"]:
                    st.session_state["active_node_id"] = clean_clicked
                    st.rerun()

        with action_col:
            # Handle Sidebar control using the currently active role node
            active_role = st.session_state.get("active_node_id") or search_term
            self._render_active_action_panel(active_role, all_roles)

        self._render_statistics(hierarchy_service)

    def _render_echarts_visualization(
        self, 
        tree_nodes: List[HierarchyNode], 
        highlight_roles: Optional[Set[str]] = None,
        drift_data: Any = None,
        active_overlay: str = "Standard Tree",
        node_status_color_func: Optional[Any] = None
    ) -> Optional[str]:
        """Render highly responsive ECharts tree structure and return selected node ID"""
        try:
            from streamlit_echarts import st_echarts

            if not tree_nodes:
                st.info("No role hierarchy to display")
                return None

            rbac_data: Dict[str, Any] = self._build_echarts_data(
                tree_nodes, 
                highlight_roles, 
                drift_data, 
                active_overlay,
                node_status_color_func
            )
            echarts_options: Dict[str, Any] = self._build_echarts_options(rbac_data)

            # Register dynamic event handler for clicks on node items
            events = {
                "click": "function(params) { return params.name; }"
            }

            clicked_value = st_echarts(
                options=echarts_options, 
                events=events, 
                height="700px",  # Further expansion to allow for deeper/wider structures
                key="interactive_hierarchy_canvas"
            )
            return clicked_value

        except ImportError:
            st.error("📦 streamlit-echarts not installed. Install with: `pip install streamlit-echarts`")
            return None
        except Exception as e:
            st.error(f"❌ Error rendering hierarchy: {str(e)}")
            logger.exception("Hierarchy visualization error")
            return None

    def _render_active_action_panel(self, active_role_name: Optional[str], all_roles: List[Any]) -> None:
        """Render context-aware management controls for selected node"""
        st.markdown("#### ⚡ Active Node Control")
        
        if not active_role_name:
            st.info("💡 Click on a node inside the tree canvas to open actions.")
            return

        # Find role details
        role_record = next((r for r in all_roles if r.role_name == active_role_name), None)
        
        st.success(f"Selected: **{active_role_name}**")
        if role_record:
            st.caption(f"Scope: `{role_record.role_scope}` | Owner: `{role_record.business_owner or 'Unassigned'}`")

        with st.container(border=True):
            st.markdown(f"**Quick Actions for `{active_role_name}`:**")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔧 Mutate Grants", use_container_width=True, help="Modify existing permissions in the Studio"):
                    st.session_state["selected_mutation_role"] = active_role_name
                    st.session_state["active_tab"] = "Role Mutation Studio"
                    st.rerun()

                if st.button("🚀 Add Child", use_container_width=True, help="Create a new role under this one"):
                    st.session_state["provisioning_parent_role"] = active_role_name
                    st.session_state["active_tab"] = "Lifecycle Provisioning"
                    st.rerun()

            with col2:
                if st.button("👥 Assign Users", use_container_width=True, help="Assign users to this role"):
                    st.session_state["assign_target_role"] = active_role_name
                    # Note: User Management is on a different page
                    st.switch_page("pages/5_User_Management.py")

                if st.button("📊 View Drift", use_container_width=True, help="Investigate baseline drift"):
                    st.session_state["drift_focus_role"] = active_role_name
                    st.session_state["active_tab"] = "Reconciliation & Drift"
                    st.rerun()

            if st.button("📋 Clone Structure", use_container_width=True):
                st.session_state["cloning_source_role"] = active_role_name
                st.session_state["active_tab"] = "Lifecycle Provisioning"
                st.rerun()

            st.divider()
            
            if st.button("❌ Deselect Node", use_container_width=True, type="secondary"):
                st.session_state["active_node_id"] = None
                st.rerun()

            st.caption("ℹ️ *Clicking these actions will automatically route you to the correct workspace.*")

    def _build_echarts_data(
        self, 
        tree_nodes: List[HierarchyNode], 
        highlight_roles: Optional[Set[str]] = None,
        drift_data: Any = None,
        active_overlay: str = "Standard Tree",
        node_status_color_func: Optional[Any] = None
    ) -> Dict[str, Any]:
        """Build ECharts data structure from hierarchy nodes"""
        if len(tree_nodes) == 1:
            return self._convert_node_to_echarts(tree_nodes[0], highlight_roles, drift_data, active_overlay, node_status_color_func)

        return {
            "name": "roles",
            "children": [self._convert_node_to_echarts(root, highlight_roles, drift_data, active_overlay, node_status_color_func) for root in tree_nodes],
            "itemStyle": {"color": "transparent", "borderWidth": 0},
            "lineStyle": {"color": "transparent", "width": 0},
            "label": {"show": False},
        }

    def _has_highlighted_descendant(self, node: HierarchyNode, highlight_roles: Set[str]) -> bool:
        """Check if a node or any of its descendants are highlighted"""
        if node.role_name in highlight_roles:
            return True
        return any(self._has_highlighted_descendant(child, highlight_roles) for child in node.children)

    def _convert_node_to_echarts(
        self, 
        node: HierarchyNode, 
        highlight_roles: Optional[Set[str]] = None,
        drift_data: Any = None,
        active_overlay: str = "Standard Tree",
        node_status_color_func: Optional[Any] = None
    ) -> Dict[str, Any]:
        """Convert HierarchyNode to ECharts with smooth pill layouts and dynamic sizing"""
        # Active node highlighted either from visual click, focus search bar, or user role path
        is_focused = highlight_roles and node.role_name in highlight_roles
        is_actively_clicked = st.session_state.get("active_node_id") == node.role_name

        border_width = 2.0
        
        # Color initialization
        text_color = "#0d304d"
        
        # Use Dynamic Status coloring if provided
        if node_status_color_func:
            color = node_status_color_func(node.role_name)
        elif node.is_root:
            color = "#0d304d"   # Deep navy for root roles
        elif len(node.children) > 0:
            color = "#2792a1"   # Teal for parent roles
        else:
            color = "#5db5c8"   # Light teal for leaf roles

        # Overlay Overrides
        if active_overlay == "Drift Overlay" and drift_data:
            if node.role_name in drift_data.missing_roles:
                color = "#F44336" # Red for missing
                text_color = "#F44336"
            elif node.role_name in drift_data.aligned_roles:
                color = "#4CAF50" # Green for aligned
                text_color = "#4CAF50"
            else:
                color = "#9E9E9E" # Gray for unknown/rogue
        
        elif active_overlay == "Temporary Grants":
            # Heuristic for demo: roles with 'TMP' or 'TEMP' or 'DEMO'
            if any(p in node.role_name.upper() for p in ["TMP", "TEMP", "DEMO"]):
                color = "#FFB81C" # Amber
                text_color = "#E65100"

        elif active_overlay == "Activity Heatmap":
            # Using depth as a proxy for heatmap colors
            shades = ["#004D40", "#00796B", "#009688", "#4DB6AC", "#B2DFDB"]
            idx = min(node.depth, len(shades) - 1)
            color = shades[idx]
            text_color = color

        # Finally apply selection/focus colors over overlay defaults
        if is_actively_clicked:
            color = "#FF5722"       # 🔥 Vibrant Coral/Orange for the live selection
            text_color = "#FF5722"
            border_width = 5.0      # Thickest border to emphasize selection
        elif is_focused:
            color = "#FFB81C"       # 🌟 Gold/Amber for search matches
            text_color = "#FFB81C"
            border_width = 3.5

        scope_icon = {"ACCOUNT": "👤", "DATABASE": "🗄️", "SCHEMA": "📁"}.get(node.role_scope, "")
        display_label = f"{node.role_name} {scope_icon}".strip()

        # DYNAMIC BOX SIZE - Slightly more compact to reduce horizontal footprint
        dynamic_width = max(100, len(display_label) * 8.5)

        node_data: Dict[str, Any] = {
            "name": display_label,
            "symbol": "roundRect",
            "symbolSize": [dynamic_width, 36],
            "itemStyle": {
                "color": "#ffffff", 
                "borderColor": color, 
                "borderWidth": border_width,
                "borderRadius": 20,
                "shadowColor": "rgba(0, 0, 0, 0.08)", 
                "shadowBlur": 4, 
                "shadowOffsetY": 2
            },
            "lineStyle": {"color": "transparent", "width": 0} if node.is_root else {},
            "label": {
                "color": text_color,
                "fontWeight": "bold" if (is_focused or is_actively_clicked) else "normal",
                "padding": [0, 10], # Internal padding for text breathing room
            }
        }

        if node.children:
            if highlight_roles:
                filtered_children = [
                    self._convert_node_to_echarts(child, highlight_roles, drift_data, active_overlay, node_status_color_func)
                    for child in node.children
                    if self._has_highlighted_descendant(child, highlight_roles)
                ]
                if filtered_children:
                    node_data["children"] = filtered_children
            else:
                node_data["children"] = [
                    self._convert_node_to_echarts(child, highlight_roles, drift_data, active_overlay, node_status_color_func) 
                    for child in node.children
                ]

        return node_data

    def _build_echarts_options(self, rbac_data: Dict[str, Any]) -> Dict[str, Any]:
        """Build complete ECharts configuration options prioritizing high readability and compactness"""
        return {
            "backgroundColor": "transparent",
            "tooltip": {
                "trigger": "item",
                "triggerOn": "mousemove",
                "backgroundColor": "rgba(13, 48, 77, 0.95)",
                "borderColor": "#2792a1",
                "textStyle": {"color": "#fff", "fontSize": 12},
                "padding": [8, 10],
            },
            "series": [
                {
                    "type": "tree",
                    "data": [rbac_data],
                    # Expanded margins to use more of the available canvas
                    "top": "5%",
                    "left": "8%",
                    "bottom": "5%",
                    "right": "8%",
                    "edgeShape": "curve",
                    "orient": "TB",
                    "roam": True,  # Allows zoom & drag
                    "expandAndCollapse": True,
                    "symbol": "roundRect",
                    "symbolSize": [160, 34], # LAYOUT HINT: Tells ECharts to reserve horizontal space for pills
                    "initialTreeDepth": -1,
                    "edgeForkPosition": "33%", # Moves the fork point higher up to avoid line clutter
                    "separation": [1.5, 3], # MARGIN FIX: Increased multipliers to ensure nodes NEVER touch
                    "label": {
                        "position": "inside",
                        "verticalAlign": "middle",
                        "align": "center",
                        "fontSize": 11,
                        "fontWeight": 600,
                        "fontFamily": "Monaco, 'Courier New', monospace",
                        "overflow": "truncate",
                    },
                    "leaves": {
                        "label": {
                            "position": "inside",
                        }
                    },
                    "lineStyle": {"color": "#cbd5e1", "width": 2, "opacity": 0.8, "curveness": 0.4},
                    "itemStyle": {
                        "borderWidth": 1.5,
                    },
                    "animationDuration": 400,
                    "animationDurationUpdate": 400,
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

    def _render_legend(self, rbac_source: str = "CONTROL") -> None:
        """Render the node color legend as an overlay stacked in the top-left corner of the visual canvas"""
        
        # Base legend items
        items = [
            ("#FFB81C", "Gold — Search Match"),
            ("#FF5722", "Coral — Active Selection")
        ]

        if rbac_source == "SNOWFLAKE":
            items.insert(0, ("#7f8c8d", "Grey — System Roles"))
            items.insert(1, ("#3498db", "Blue — InterLock Managed"))
            items.insert(2, ("#e67e22", "Orange — Rogue Roles"))
        else:
            items.insert(0, ("#0d304d", "Navy — Root (top)"))
            items.insert(1, ("#2792a1", "Teal — Parent"))

        # HTML template for a single legend item row
        def get_badge_html(color: str, text: str) -> str:
            return f"""
            <div style="
                display: flex; 
                align-items: center; 
                gap: 10px; 
                margin-bottom: 6px;
             border-radius: 4px;
            ">
                <span style="
                    display: inline-block; 
                    width: 12px; 
                    height: 12px; 
                    background-color: {color}; 
                    border-radius: 3px; 
                    border: 1px solid rgba(0,0,0,0.15);
                    flex-shrink: 0;
                "></span>
                <span style="
                    font-weight: 600; 
                    color: #475569; 
                    font-size: 11px;
                    font-family: inherit;
                    white-space: nowrap;
                ">{text}</span>
            </div>
            """

        badges = "".join([get_badge_html(color, text) for color, text in items])

        # Custom CSS styling to overlay the legend on top of the ECharts canvas
        st.markdown(
            f"""
            <div style="
                position: absolute;
                top: 15px;
                left: 15px;
                z-index: 1000;
                background-color: rgba(255, 255, 255, 0.9);
                backdrop-filter: blur(4px);
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 12px;
                max-width: 250px;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08);
                pointer-events: none; /* Allows user to click/drag chart elements beneath the legend */
            ">
                <div style="font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; font-weight: 700; margin-bottom: 6px;">
                    Canvas Legend
                </div>
                {badges}
            </div>
            """,
            unsafe_allow_html=True
        )
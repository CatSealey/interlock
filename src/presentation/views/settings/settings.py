import logging
from typing import Dict, Any

import streamlit as st
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.utils.ui.page_discovery import discover_pages_config

logger = logging.getLogger(__name__)


class SettingsComponent(StreamlitComponent):
    """Compact Tree View Component for settings with inline expand/collapse controls."""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self.settings_service = self.container.get('settings_service')

    def render(self) -> None:
        st.caption("Select which pages and tabs to show in the app")

        cache = self.settings_service._get_cache() or {}
        pages_config = discover_pages_config()

        # Initialize session states for check values and expander states
        self._initialize_state(pages_config, cache)

        # Quick Actions
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✓ Show All", use_container_width=True, key="show_all"):
                self._bulk_toggle(pages_config, True)
                st.rerun()
        with col2:
            # Save Button
            if st.button("💾 Save Settings", type="primary", use_container_width=True):
                updated_settings = self._collect_form_state(pages_config)
                self._save_changes_batch(updated_settings)

        st.divider()

        # Tree View Implementation
        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue

            page_label = config.get("label", page_id)
            tabs = config.get("tabs", [])
            page_key = f"page_val_{page_id}"
            expand_key = f"expand_{page_id}"

            # ------------------------------------------------------------------
            # Parent Row Layout: [ Toggle Chevron | Checkbox | Page Label ]
            # ------------------------------------------------------------------
            if tabs:
                col_chevron, col_cb, col_lbl = st.columns([0.05, 0.05, 0.90])
                
                with col_chevron:
                    # Toggle expand/collapse inline button
                    is_expanded = st.session_state.get(expand_key, False)
                    icon = "∨" if is_expanded else "＞"
                    if st.button(icon, key=f"btn_expand_{page_id}", help="Toggle sub-tabs"):
                        st.session_state[expand_key] = not is_expanded
                        st.rerun()

                with col_cb:
                    st.checkbox(
                        "P",
                        key=page_key,
                        on_change=self._on_parent_change,
                        args=(page_id, tabs),
                        label_visibility="collapsed"
                    )

                with col_lbl:
                    st.markdown(f"**{page_label}**")

                # --------------------------------------------------------------
                # Child Tabs Layout (Only rendered if expanded)
                # --------------------------------------------------------------
                if st.session_state.get(expand_key, False):
                    for tab_name in tabs:
                        tab_key = f"tab_val_{page_id}_{tab_name}"
                        
                        # Indented columns: [ Blank Indent | Checkbox | Tab Name ]
                        col_indent, col_cb_child, col_lbl_child = st.columns([0.08, 0.05, 0.87])
                        
                        with col_cb_child:
                            st.checkbox(
                                "T",
                                key=tab_key,
                                on_change=self._on_child_change,
                                args=(page_id, tabs),
                                label_visibility="collapsed"
                            )
                        with col_lbl_child:
                            st.caption(tab_name)

            else:
                # Flat row layout for pages without child tabs
                col_spacer, col_cb, col_lbl = st.columns([0.05, 0.05, 0.90])
                with col_cb:
                    st.checkbox(
                        "P",
                        key=page_key,
                        label_visibility="collapsed"
                    )
                with col_lbl:
                    st.markdown(f"**{page_label}**")

        st.divider()

        # Save Button
        if st.button("💾 Save Settings", type="primary", use_container_width=True):
            updated_settings = self._collect_form_state(pages_config)
            self._save_changes_batch(updated_settings)

    # ------------------------------------------------------------------
    # Helper & Callback Methods
    # ------------------------------------------------------------------

    def _initialize_state(self, pages_config: Dict[str, Any], cache: Dict[str, Any]) -> None:
        """Populate initial session state variables for checkboxes and expansion state."""
        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue

            # Parent checkbox state
            page_key = f"page_val_{page_id}"
            if page_key not in st.session_state:
                st.session_state[page_key] = cache.get(page_id, {}).get("visible", True)

            # Expansion state (default = False for collapsed)
            expand_key = f"expand_{page_id}"
            if expand_key not in st.session_state:
                st.session_state[expand_key] = False

            # Child checkbox state
            for tab_name in config.get("tabs", []):
                tab_key = f"tab_val_{page_id}_{tab_name}"
                if tab_key not in st.session_state:
                    tab_visible = cache.get(page_id, {}).get("tabs", {}).get(tab_name, True)
                    st.session_state[tab_key] = tab_visible

    def _on_parent_change(self, page_id: str, tabs: list) -> None:
        """Callback: When parent changes, update all children to match."""
        parent_state = st.session_state[f"page_val_{page_id}"]
        for tab_name in tabs:
            st.session_state[f"tab_val_{page_id}_{tab_name}"] = parent_state

    def _on_child_change(self, page_id: str, tabs: list) -> None:
        """Callback: If any child is checked, enable parent; if all unchecked, disable parent."""
        any_active = any(st.session_state.get(f"tab_val_{page_id}_{t}", False) for t in tabs)
        st.session_state[f"page_val_{page_id}"] = any_active

    def _bulk_toggle(self, pages_config: Dict[str, Any], state: bool) -> None:
        """Toggle all parent and child checkboxes at once."""
        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue
            st.session_state[f"page_val_{page_id}"] = state
            for tab_name in config.get("tabs", []):
                st.session_state[f"tab_val_{page_id}_{tab_name}"] = state

    def _collect_form_state(self, pages_config: Dict[str, Any]) -> Dict[str, Any]:
        """Gather current state from session state into payload format."""
        form_state = {}
        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue

            page_val = st.session_state.get(f"page_val_{page_id}", True)
            tabs_state = {}
            for tab_name in config.get("tabs", []):
                tabs_state[tab_name] = st.session_state.get(f"tab_val_{page_id}_{tab_name}", True)

            form_state[page_id] = {
                "visible": page_val,
                "tabs": tabs_state
            }
        return form_state

    def _save_changes_batch(self, updated_settings: Dict[str, Any]) -> None:
        """Batch save settings to DB in a single execution step"""
        try:
            if hasattr(self.settings_service, 'save_batch_settings'):
                self.settings_service.save_batch_settings(updated_settings)
            else:
                self.settings_service.repository.save_batch(updated_settings)

            if hasattr(self.settings_service, '_invalidate_cache'):
                self.settings_service._invalidate_cache()

            if "_settings_service_cache" in st.session_state:
                del st.session_state["_settings_service_cache"]
            if "app_settings_service" in st.session_state:
                del st.session_state["app_settings_service"]

            st.success("✅ Settings saved successfully!")
        except Exception as e:
            logger.error(f"Error saving settings: {str(e)}")
            st.error(f"❌ Error saving settings: {str(e)}")

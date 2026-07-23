import logging
from typing import Dict, Any

import streamlit as st
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.utils.ui.page_discovery import discover_pages_config

logger = logging.getLogger(__name__)


class SettingsComponent(StreamlitComponent):
    """Component for managing app feature visibility with dynamic parent/child toggles."""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self.settings_service = self.container.get('settings_service')

    def render(self) -> None:
        st.caption("Select which pages and tabs to show in the app")

        cache = self.settings_service._get_cache() or {}
        pages_config = discover_pages_config()

        # Initialize Session State values from cache if not already loaded
        self._initialize_state(pages_config, cache)

        # Quick Actions
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✓ Show All", use_container_width=True, key="show_all"):
                self._bulk_toggle(pages_config, True)
                st.rerun()
        with col2:
            if st.button("✗ Hide All", use_container_width=True, key="hide_all"):
                self._bulk_toggle(pages_config, False)
                st.rerun()

        st.divider()

        # Tree-view UI
        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue

            page_label = config.get("label", page_id)
            tabs = config.get("tabs", [])
            page_key = f"page_val_{page_id}"

            # Parent Checkbox Row
            col_cb, col_lbl = st.columns([0.08, 9.92])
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

            # Child Checkboxes Row
            if tabs:
                for tab_name in tabs:
                    tab_key = f"tab_val_{page_id}_{tab_name}"
                    col_indent, col_cb_child, col_lbl_child = st.columns([0.5, 0.08, 9.42])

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

        st.divider()

        # Save Button
        if st.button("💾 Save Settings", type="primary", use_container_width=True):
            updated_settings = self._collect_form_state(pages_config)
            self._save_changes_batch(updated_settings)

    # ------------------------------------------------------------------
    # Helper & Callback Methods
    # ------------------------------------------------------------------

    def _initialize_state(self, pages_config: Dict[str, Any], cache: Dict[str, Any]) -> None:
        """Populate initial session state variables if they don't exist yet."""
        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue

            page_key = f"page_val_{page_id}"
            if page_key not in st.session_state:
                st.session_state[page_key] = cache.get(page_id, {}).get("visible", True)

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
            
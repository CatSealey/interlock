"""Settings component for managing app configuration"""

import logging
from typing import Dict, Any

import streamlit as st
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.utils.ui.page_discovery import discover_pages_config

logger = logging.getLogger(__name__)


class SettingsComponent(StreamlitComponent):
    """Component for managing app feature visibility"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self.settings_service = self.container.get('settings_service')

    def render(self) -> None:
        """Render the settings component inside a batch form using dynamically discovered pages."""
        st.caption("Select which pages and tabs to show in the app")

        cache = self.settings_service._get_cache() or {}

        # Dynamically discover real application metadata from files instead of hardcoding
        pages_config = discover_pages_config()

        # Quick actions outside the form
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✓ Show All", use_container_width=True, key="show_all"):
                self.settings_service.show_all_pages()
                st.rerun()
        with col2:
            if st.button("✗ Hide All", use_container_width=True, key="hide_all"):
                self.settings_service.hide_all_pages()
                st.rerun()

        st.divider()

        # Wrap in form to prevent script reruns on every individual checkbox click
        with st.form(key="visibility_settings_form", clear_on_submit=False):
            form_state: Dict[str, Any] = {}

            for page_id, config in pages_config.items():
                if page_id in ("0_Home", "13_Settings"):
                    continue

                page_label = config.get("label", page_id)
                page_visible = cache.get(page_id, {}).get("visible", True)
                tabs = config.get("tabs", [])

                col_checkbox, col_label = st.columns([0.08, 9.92])
                with col_checkbox:
                    page_val = st.checkbox(
                        "P",
                        value=page_visible,
                        key=f"form_page_{page_id}",
                        label_visibility="collapsed"
                    )
                with col_label:
                    st.markdown(f"**{page_label}**")

                tabs_state = {}
                if tabs:
                    for tab_name in tabs:
                        tab_visible = cache.get(page_id, {}).get("tabs", {}).get(tab_name, True)

                        col_indent, col_checkbox, col_label = st.columns([0.5, 0.08, 9.42])
                        with col_checkbox:
                            tab_val = st.checkbox(
                                "T",
                                value=tab_visible,
                                key=f"form_tab_{page_id}_{tab_name}",
                                label_visibility="collapsed"
                            )
                        with col_label:
                            st.caption(tab_name)
                        
                        tabs_state[tab_name] = tab_val

                form_state[page_id] = {
                    "visible": page_val,
                    "tabs": tabs_state
                }

            st.divider()

            submitted = st.form_submit_button("💾 Save Settings", use_container_width=True)
            if submitted:
                self._save_changes_batch(form_state)
                st.rerun()

    def _save_changes_batch(self, updated_settings: Dict[str, Any]) -> None:
        """Batch save settings to DB in a single execution step"""
        try:
            if hasattr(self.settings_service, 'save_batch_settings'):
                self.settings_service.save_batch_settings(updated_settings)
            else:
                self.settings_service.repository.save_batch(updated_settings)

            # Clear cache cleanly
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

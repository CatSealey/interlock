"""Settings View Component for managing page visibility and developer settings."""

import logging
from typing import Dict, Any

import streamlit as st
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.utils.ui.page_discovery import discover_pages_config
from src.infrastructure.provider_config import provider_display_name
from src.domain.core.exceptions import AppError

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class SettingsComponent(StreamlitComponent):
    """Compact Tree View Component with tightened layout spacing."""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.settings_service = self.container.get('settings_service')

    def _inject_compact_css(self) -> None:
        """Inject custom CSS to shrink buttons and tighten row spacing."""
        st.markdown(
            """
            <style>
            /* Make chevron expand buttons small, square, and compact */
            div[data-testid="stColumn"] button[aria-label="Toggle sub-tabs"] {
                min-height: 24px !important;
                height: 24px !important;
                width: 24px !important;
                padding: 0px !important;
                font-size: 12px !important;
                line-height: 1 !important;
                margin-top: 2px !important;
            }

            /* Tighten vertical spacing between all rows in this component */
            div[data-testid="stHorizontalBlock"] {
                gap: 0.2rem !important;
                align-items: center !important;
                margin-bottom: -6px !important;
            }

            /* Reduce padding around checkboxes */
            div[data-testid="stCheckbox"] {
                min-height: 0px !important;
                margin-top: 2px !important;
            }

            /* Align captions and markdown text cleanly with checkboxes */
            div[data-testid="stMarkdownContainer"] p {
                margin-bottom: 0px !important;
            }
            </style>
            """,
            unsafe_allow_html=True
        )

    def render(self) -> None:
        # Apply CSS overrides for compact layout
        """Execute the render operation."""
        self._inject_compact_css()

        cache = self.settings_service.get_all_settings() or {}
        pages_config = discover_pages_config()

        # Initialize session state only once per session/cache update
        self._initialize_state(pages_config, cache)

        # Quick Actions
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✓ Show All", use_container_width=True, key="btn_show_all"):
                self._bulk_toggle(pages_config, True)
                st.rerun()
        with col2:
            if st.button(
                "💾 Save Settings", type="primary",
                use_container_width=True, key="btn_save_settings"):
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
            # Parent Row Layout: [ Small Chevron | Checkbox | Page Label ]
            # Column ratios adjusted to keep elements tight together
            # ------------------------------------------------------------------
            if tabs:
                col_chevron, col_cb, col_lbl = st.columns([0.03, 0.03, 0.94])

                with col_chevron:
                    is_expanded = st.session_state.get(expand_key, False)
                    icon = "▼" if is_expanded else "❯"

                    # Using on_click callback instead of manually triggering st.rerun()
                    st.button(
                        icon,
                        key=f"btn_expand_toggle_{page_id}",
                        on_click=self._toggle_expansion,
                        args=(expand_key,)
                    )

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
                # Child Tabs Layout (Rendered if expanded)
                # --------------------------------------------------------------
                if st.session_state.get(expand_key, False):
                    for tab_name in tabs:
                        tab_key = f"tab_val_{page_id}_{tab_name}"

                        # Indented columns: [ Blank Spacer | Checkbox | Tab Label ]
                        _, col_cb_child, col_lbl_child = st.columns([0.05, 0.03, 0.92])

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
                _, col_cb, col_lbl = st.columns([0.03, 0.03, 0.94])
                with col_cb:
                    st.checkbox(
                        "P",
                        key=page_key,
                        label_visibility="collapsed"
                    )
                with col_lbl:
                    st.markdown(f"**{page_label}**")

        # Developer Settings Section
        st.divider()
        with st.expander("🛠️ Developer & Mocking Settings", expanded=False):
            st.caption("Testing utilities for feature development")

            mock_scim = st.toggle(
                "Simulate SCIM Environment",
                value=st.session_state.get('mock_scim_enabled', False),
                help=f"When enabled, the app behaves as if a "
                     f"SCIM Security Integration is present in {PROVIDER_NAME}."
            )

            if mock_scim != st.session_state.get('mock_scim_enabled', False):
                st.session_state['mock_scim_enabled'] = mock_scim
                st.rerun()

    # ------------------------------------------------------------------
    # Helper & Callback Methods
    # ------------------------------------------------------------------

    def _initialize_state(self, pages_config: Dict[str, Any], cache: Dict[str, Any]) -> None:
        """Populate initial session state variables for checkboxes and expansion state."""
        # Use a guard flag so initial cache state is only set once per page load,
        # preventing user modifications from being overwritten on re-renders.
        if st.session_state.get("_settings_initialized"):
            return

        for page_id, config in pages_config.items():
            if page_id in ("0_Home", "13_Settings"):
                continue

            page_key = f"page_val_{page_id}"
            if page_key not in st.session_state:
                st.session_state[page_key] = cache.get(page_id, {}).get("visible", True)

            expand_key = f"expand_{page_id}"
            if expand_key not in st.session_state:
                st.session_state[expand_key] = False

            for tab_name in config.get("tabs", []):
                tab_key = f"tab_val_{page_id}_{tab_name}"
                if tab_key not in st.session_state:
                    tab_visible = cache.get(page_id, {}).get("tabs", {}).get(tab_name, True)
                    st.session_state[tab_key] = tab_visible

        st.session_state["_settings_initialized"] = True

    def _toggle_expansion(self, expand_key: str) -> None:
        """Callback to toggle expand/collapse state cleanly without manual reruns."""
        st.session_state[expand_key] = not st.session_state.get(expand_key, False)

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

            # Clear session state cache flags so fresh settings reload on next run
            st.session_state.pop("_settings_initialized", None)
            if "_settings_service_cache" in st.session_state:
                del st.session_state["_settings_service_cache"]
            if "app_settings_service" in st.session_state:
                del st.session_state["app_settings_service"]

            st.success("✅ Settings saved successfully!")
        except AppError as e:
            logger.error('Error saving settings: %s', str(e))
            st.error(f"❌ Error saving settings: {str(e)}")

"""Custom navigation sidebar respecting visibility settings"""

import streamlit as st
from src.utils.ui.visibility_settings import (
    get_all_pages_config,
    get_page_visibility,
    get_page_label,
)


class CustomNavigation:
    """Custom navigation respecting page/tab visibility"""

    def __init__(self) -> None:
        """Initialize the component."""
        self.pages_config = get_all_pages_config()

    def render_sidebar(self) -> None:
        """Render custom navigation sidebar"""
        with st.sidebar:
            st.markdown("### 📍 Navigation")

            # Visible pages only
            visible_pages = [
                page_id
                for page_id in sorted(self.pages_config.keys())
                if get_page_visibility(page_id)
            ]

            if not visible_pages:
                st.warning("All pages hidden! Go to Settings to show pages.")
                if st.button("⚙️ Settings", key="nav_settings", width="stretch"):
                    st.switch_page("pages/13_Settings.py")
                return

            # Render visible pages as buttons
            for page_id in visible_pages:
                # config = self.pages_config[page_id]
                page_label = get_page_label(page_id)

                # Map page ID to file path
                page_file = f"pages/{page_id}.py"

                if st.button(page_label, key=f"nav_{page_id}", width="stretch"):
                    st.switch_page(page_file)

            st.divider()

            # Settings button
            st.markdown("### ⚙️ Configuration")
            if st.button("⚙️ Settings", key="nav_settings_footer", width="stretch"):
                st.switch_page("pages/13_Settings.py")

            st.divider()

            # Help
            st.markdown("### ❓ Help")
            if st.button("📖 Knowledge Base", key="nav_kb", width="stretch"):
                st.switch_page("pages/12_Knowledge_Base.py")

    def render_quick_nav(self) -> None:
        """Render quick navigation as buttons"""
        st.markdown("### Quick Navigation")

        visible_pages = [
            page_id
            for page_id in sorted(self.pages_config.keys())
            if get_page_visibility(page_id) and page_id != "13_Settings"
        ]

        if not visible_pages:
            st.info("All pages are hidden. Go to Settings to show pages.")
            if st.button("⚙️ Go to Settings"):
                st.switch_page("pages/13_Settings.py")
            return

        # Show in grid
        cols = st.columns(min(3, len(visible_pages)))
        for idx, page_id in enumerate(visible_pages):
            page_label = get_page_label(page_id)
            page_file = f"pages/{page_id}.py"

            with cols[idx % len(cols)]:
                if st.button(page_label, key=f"quick_{page_id}", width="stretch"):
                    st.switch_page(page_file)

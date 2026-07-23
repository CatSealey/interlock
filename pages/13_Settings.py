"""
InterLock Settings Page

Manage app configuration including page and tab visibility.
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "⚙️ Settings",
    "tabs": [],
}

from src.application.container import get_application_container
from src.presentation.views.settings import SettingsComponent
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.visibility_settings import initialize_visibility_settings

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "13_Settings"
container = get_application_container()
initialize_visibility_settings()

st.markdown("### ⚙️ Settings")
st.caption("Manage app configuration and visibility")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_settings_guide = not st.session_state.get("show_settings_guide", False)

show_guide = st.session_state.get("show_settings_guide", False)

# ============================================================================
# LAYOUT
# ============================================================================

# Responsive layout: Full-width when guide hidden, 60/40 split when active
guide_col = None
if show_guide:
    main_col, guide_col = st.columns([0.6, 0.4], gap="small")
else:
    main_col = st.container()

with main_col:
    # Render Settings Component
    settings = SettingsComponent(container)
    settings.render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
    with guide_col:
        render_guide_sidebar("src/domain/documentation/guides/settings_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
⚙️ **Settings** — Powered by InterLock
Customize your app experience with page and tab visibility controls.
"""
)

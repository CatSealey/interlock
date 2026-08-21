"""
InterLock Settings Page

Manage app configuration including page and tab visibility.
"""

from __future__ import annotations

import logging
import streamlit as st

from src.utils.ui.page_types import PageMetadata

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "Settings",
    "tabs": [],
}

from src.application.container import get_application_container
from src.presentation.views.settings import SettingsComponent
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

# ============================================================================
# LAYOUT
# ============================================================================

main_col = st.container()

with main_col:
    # Render Settings Component
    settings = SettingsComponent(container)
    settings.render()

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

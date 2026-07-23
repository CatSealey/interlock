"""
InterLock Settings Page

Manage app configuration including page and tab visibility.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.views.settings import SettingsComponent
from src.utils.ui.visibility_settings import initialize_visibility_settings

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="InterLock Settings",
    page_icon="⚙️",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()
initialize_visibility_settings()

# ============================================================================
# HEADER
# ============================================================================

st.markdown("### ⚙️ Settings")
st.caption("Manage app configuration and visibility")

# ============================================================================
# SETTINGS COMPONENT
# ============================================================================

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

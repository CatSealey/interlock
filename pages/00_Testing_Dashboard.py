"""
InterLock Testing Dashboard - Local Development & Testing Tools

Only visible when running in local development mode.
Test and verify:
1. Overview - Test overview and status
2. Feature Test - Feature testing
3. Architecture - Architecture information
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🧪 Testing Dashboard",
    "tabs": [
        "📊 Overview",
        "🧪 Feature Test",
        "🏗️ Architecture",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.testing import (
    ArchitectureTab,
    FeatureTestTab,
    OverviewTab,
)
from src.utils.platform.environment_detector import get_environment_detector
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# ENVIRONMENT CHECK - HIDE TESTING DASHBOARD IN DEPLOYED APPS
# ============================================================================

detector = get_environment_detector()

if not detector.is_local_dev():
    st.error(
        f"""
        ❌ **Testing Dashboard Not Available**

        This page is only available in local development mode.

        Current Environment: {detector.get_display_name()}

        If you're developing locally, ensure you're using a personal development connection.
        """
    )
    st.stop()

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "00_Testing_Dashboard"
container = get_application_container()

st.markdown("### 🧪 Testing Dashboard")
st.caption("Local Development & Testing Tools")

# Show development environment indicator
st.info(f"📍 {detector.get_display_name()}")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_testing_guide = not st.session_state.get("show_testing_guide", False)

show_guide = st.session_state.get("show_testing_guide", False)

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

# Responsive layout: Full-width when guide hidden, 60/40 split when active
guide_col = None
if show_guide:
    main_col, guide_col = st.columns([0.6, 0.4], gap="small")
else:
    main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map metadata tab names to component instances
tab_components = {
    "📊 Overview": OverviewTab(container),
    "🧪 Feature Test": FeatureTestTab(container),
    "🏗️ Architecture": ArchitectureTab(container),
}

# Dynamic rendering loop preventing index errors when tabs are hidden in settings
for tab_container, tab_name in zip(tabs, visible_tabs):
    with tab_container:
        if tab_name in tab_components:
            tab_components[tab_name].render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
    with guide_col:
        render_guide_sidebar("src/domain/documentation/guides/testing_dashboard_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🧪 **Testing Dashboard** — Powered by InterLock
Development and testing tools for feature verification.
"""
)

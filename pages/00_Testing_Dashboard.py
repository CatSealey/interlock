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

from src.application.container import get_application_container
from src.presentation.views.testing import (
    ArchitectureTab,
    FeatureTestTab,
    OverviewTab,
)
from src.utils.platform.environment_detector import get_environment_detector

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="InterLock Testing Dashboard",
    page_icon="🧪",
    layout="wide",
)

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

container = get_application_container()

st.markdown("### 🧪 Testing Dashboard")
st.caption("Local Development & Testing Tools")

# Show development environment indicator
st.info(f"📍 {detector.get_display_name()}")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "📊 Overview",
    "🧪 Feature Test",
    "🏗️ Architecture",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    OverviewTab(container).render()

with tabs[1]:
    FeatureTestTab(container).render()

with tabs[2]:
    ArchitectureTab(container).render()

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

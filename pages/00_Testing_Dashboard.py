"""
InterLock Testing Dashboard - Development & Testing Tools

Test and verify:
1. Overview - Test overview and status
2. Mock Data - Mock data generation
3. Feature Test - Feature testing
4. Architecture - Architecture information
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.testing_components import (
    ArchitectureTab,
    FeatureTestTab,
    MockDataTab,
    OverviewTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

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
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("🧪 Testing Dashboard")
st.caption("Development & Testing Tools")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "📊 Overview",
    "🎭 Mock Data",
    "🧪 Feature Test",
    "🏗️ Architecture",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    OverviewTab(container).render()

with tabs[1]:
    MockDataTab(container).render()

with tabs[2]:
    FeatureTestTab(container).render()

with tabs[3]:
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

"""
InterLock Health Checks - Continuous Posture Auditing

This module continuously audits governance health across 5 dimensions:
1. Inactive Identity & Dormancy Sweeper - Identify stale users & orphaned roles
2. High-Privilege Footprint Tracker - Monitor ACCOUNTADMIN distribution
3. Future Grants Alignment Verification - Ensure new objects are governed
4. Network Perimeter & Data Share Monitor - Audit external exposures
5. Compute Resource & Wastage Auditor - Identify over-provisioned warehouses
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🏥 Health Checks",
    "tabs": [
        "😴 Dormancy Sweeper",
        "👑 Privilege Footprint",
        "🔮 Future Grants",
        "🌐 Network Perimeter",
        "💾 Resource Auditor",
        "📊 Health Dashboard",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.health_checks import (
    DormancySweeperTab,
    FutureGrantsTab,
    HealthDashboardTab,
    NetworkPerimeterTab,
    PrivilegeFootprintTab,
    ResourceAuditorTab,
)
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.markdown("### 🏥 Health Checks")
st.caption("Continuous Posture Auditing & Configuration Health Monitoring")

# ============================================================================
# DYNAMIC TAB VISIBILITY
# ============================================================================

# Fetch only the tabs configured as visible in settings
tabs, visible_tabs = create_visible_tabs("4_Health_Checks", PAGE_METADATA["tabs"])

# Map tab names to component instances
tab_components = {
    "😴 Dormancy Sweeper": DormancySweeperTab(container),
    "👑 Privilege Footprint": PrivilegeFootprintTab(container),
    "🔮 Future Grants": FutureGrantsTab(container),
    "🌐 Network Perimeter": NetworkPerimeterTab(container),
    "💾 Resource Auditor": ResourceAuditorTab(container),
    "📊 Health Dashboard": HealthDashboardTab(container),
}

# Render visible tabs
for tab_container, tab_name in zip(tabs, visible_tabs):
    with tab_container:
        if tab_name in tab_components:
            tab_components[tab_name].render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🏥 **Health Checks** — Powered by InterLock
Continuous monitoring of governance posture and infrastructure health.
"""
)

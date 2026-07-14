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

from src.application.container import get_application_container
from src.presentation.health_checks_components import (
    DormancySweeperTab,
    FutureGrantsTab,
    HealthDashboardTab,
    NetworkPerimeterTab,
    PrivilegeFootprintTab,
    ResourceAuditorTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("🏥 Health Checks")
st.caption("Continuous Posture Auditing & Configuration Health Monitoring")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "😴 Dormancy Sweeper",
    "👑 Privilege Footprint",
    "🔮 Future Grants",
    "🌐 Network Perimeter",
    "💾 Resource Auditor",
    "📊 Health Dashboard",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    DormancySweeperTab(container).render()

with tabs[1]:
    PrivilegeFootprintTab(container).render()

with tabs[2]:
    FutureGrantsTab(container).render()

with tabs[3]:
    NetworkPerimeterTab(container).render()

with tabs[4]:
    ResourceAuditorTab(container).render()

with tabs[5]:
    HealthDashboardTab(container).render()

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

"""
InterLock Monitoring & Observability Framework

Centralized governance health monitoring with real-time alerts and compliance tracking.
"""

from __future__ import annotations

from typing import Dict

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "Monitoring & Observability",
    "tabs": [
        "RBAC Drift",
        "Task Monitoring",
        "Alert Monitoring",
        "Data Ingestion",
        "Trust Center",
        "Access History",
        "Login History",
        "Notifications",
        "Configuration",
        "Dashboard",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.monitoring import (
    AccessHistoryTab,
    AlertMonitoringTab,
    ConfigurationTab,
    DashboardTab,
    DataIngestionTab,
    LoginHistoryTab,
    NotificationsTab,
    RBACDriftTab,
    TaskMonitoringTab,
    TrustCenterTab,
)
from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "7_Monitoring"
container = get_application_container()

st.markdown("### 📊 Monitoring & Observability")
st.caption("Centralized Governance Health Monitoring with Real-Time Alerts")

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map metadata tab names to component instances
tab_components: Dict[str, TabComponent] = {
    "RBAC Drift": RBACDriftTab(container),
    "Task Monitoring": TaskMonitoringTab(container),
    "Alert Monitoring": AlertMonitoringTab(container),
    "Data Ingestion": DataIngestionTab(container),
    "Trust Center": TrustCenterTab(container),
    "Access History": AccessHistoryTab(container),
    "Login History": LoginHistoryTab(container),
    "Notifications": NotificationsTab(container),
    "Configuration": ConfigurationTab(container),
    "Dashboard": DashboardTab(container),
}

# Dynamic rendering loop preventing index errors when tabs are hidden in settings
render_visible_tabs(tabs, visible_tabs, tab_components)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
📊 **Monitoring & Observability Framework** — Component-based architecture
All monitoring events logged to GOVERNANCE_AUDIT_LOG for complete observability.
"""
)

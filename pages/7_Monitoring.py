"""
InterLock Monitoring & Observability Framework

Centralized governance health monitoring with real-time alerts and compliance tracking.
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🔔 Monitoring & Observability",
    "tabs": [
        "🔄 RBAC Drift",
        "⚙️ Task Monitoring",
        "🔔 Alert Monitoring",
        "📥 Data Ingestion",
        "🏥 Trust Center",
        "👤 Access History",
        "🔐 Login History",
        "📮 Notifications",
        "⚙️ Configuration",
        "📈 Dashboard",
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
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "7_Monitoring"
container = get_application_container()

st.markdown("### 📊 Monitoring & Observability")
st.caption("Centralized Governance Health Monitoring with Real-Time Alerts")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_monitoring_guide = not st.session_state.get("show_monitoring_guide", False)

show_guide = st.session_state.get("show_monitoring_guide", False)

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
    "🔄 RBAC Drift": RBACDriftTab(container),
    "⚙️ Task Monitoring": TaskMonitoringTab(container),
    "🔔 Alert Monitoring": AlertMonitoringTab(container),
    "📥 Data Ingestion": DataIngestionTab(container),
    "🏥 Trust Center": TrustCenterTab(container),
    "👤 Access History": AccessHistoryTab(container),
    "🔐 Login History": LoginHistoryTab(container),
    "📮 Notifications": NotificationsTab(container),
    "⚙️ Configuration": ConfigurationTab(container),
    "📈 Dashboard": DashboardTab(container),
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
        render_guide_sidebar("src/domain/documentation/guides/monitoring_guide.md", show_guide)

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

"""
InterLock Monitoring & Observability Framework

Centralized governance health monitoring with real-time alerts and compliance tracking.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.monitoring_components import (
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
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Monitoring & Observability",
    page_icon="📊",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("📊 Monitoring & Observability")
st.caption("Centralized Governance Health Monitoring with Real-Time Alerts")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "🔄 RBAC Drift",
    "⚙️ Task Monitoring",
    "🔔 Alert Monitoring",
    "📥 Data Ingestion",
    "🏥 Trust Center",
    "👤 Access History",
    "🔐 Login History",
    "📮 Notifications",
    "⚙️ Configuration",
    "📈 Dashboard"
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    RBACDriftTab(container).render()

with tabs[1]:
    TaskMonitoringTab(container).render()

with tabs[2]:
    AlertMonitoringTab(container).render()

with tabs[3]:
    DataIngestionTab(container).render()

with tabs[4]:
    TrustCenterTab(container).render()

with tabs[5]:
    AccessHistoryTab(container).render()

with tabs[6]:
    LoginHistoryTab(container).render()

with tabs[7]:
    NotificationsTab(container).render()

with tabs[8]:
    ConfigurationTab(container).render()

with tabs[9]:
    DashboardTab(container).render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("""
📊 **Monitoring & Observability Framework** — Component-based architecture
All monitoring events logged to GOVERNANCE_AUDIT_LOG for complete observability.
""")

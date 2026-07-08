"""
InterLock Data Governance

Manage data assets, track lineage, classify sensitivity, and monitor quality.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.data_governance_components import (
    AssetCatalogTab,
    DataLineageTab,
    QualityMetricsTab,
    SensitivityLabelsTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Data Governance",
    page_icon="📊",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("📊 Data Governance")
st.caption("Manage data assets, track lineage, classify sensitivity, and monitor quality")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "📚 Asset Catalog",
    "🔀 Data Lineage",
    "📊 Quality Metrics",
    "🏷️ Sensitivity Labels",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    AssetCatalogTab(container).render()

with tabs[1]:
    DataLineageTab(container).render()

with tabs[2]:
    QualityMetricsTab(container).render()

with tabs[3]:
    SensitivityLabelsTab(container).render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("""
📊 **Data Governance Framework** — Component-based architecture
Track all data assets, lineage, quality metrics, and sensitivity classifications.
""")

"""
InterLock Data Governance

Manage data assets, track lineage, classify sensitivity, and monitor quality.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.views.data_governance import (
    AssetCatalogTab,
    DataLineageTab,
    QualityMetricsTab,
    SensitivityLabelsTab,
)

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

st.markdown("### 📊 Data Governance")
st.caption("Manage data assets, track lineage, classify sensitivity, and monitor quality")

# Show mode indicator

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

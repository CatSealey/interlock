"""
InterLock Data Governance

Manage data assets, track lineage, classify sensitivity, and monitor quality.
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "📊 Data Governance",
    "tabs": [
        "📚 Asset Catalog",
        "🔀 Data Lineage",
        "📊 Quality Metrics",
        "🏷️ Sensitivity Labels",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.data_governance import (
    AssetCatalogTab,
    DataLineageTab,
    QualityMetricsTab,
    SensitivityLabelsTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "9_Data_Governance"
container = get_application_container()

st.markdown("### 📊 Data Governance")
st.caption("Manage data assets, track lineage, classify sensitivity, and monitor quality")

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map metadata tab names to component instances
tab_components = {
    "📚 Asset Catalog": AssetCatalogTab(container),
    "🔀 Data Lineage": DataLineageTab(container),
    "📊 Quality Metrics": QualityMetricsTab(container),
    "🏷️ Sensitivity Labels": SensitivityLabelsTab(container),
}

# Dynamic rendering loop preventing index errors when tabs are hidden in settings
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
📊 **Data Governance Framework** — Component-based architecture
Track all data assets, lineage, quality metrics, and sensitivity classifications.
"""
)

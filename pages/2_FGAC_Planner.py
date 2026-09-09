"""
InterLock FGAC Planner - Fine-Grained Access Control

Implement comprehensive data protection through:
1. Row-Level Security (RLS) - Control which rows users can access
2. Column-Level Security (CLS) - Control which columns users can see
3. Fine-Grained Access Control (FGAC) - Comprehensive data protection through RLS and CLS
4. Tag-Based Dynamic Data Masking - Apply policies based on semantic tags
5. Policy Review - Review generated SQL before deployment
6. Coverage Dashboard - Monitor protection across data assets
"""

from __future__ import annotations

from typing import Dict

import logging
import streamlit as st

from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "FGAC Planner",
    "tabs": [
        "Row Access Policies (RLS)",
        "Column-Level Security (CLS)",
        "Tag-Based DDM",
        "Policy Review",
        "Coverage Dashboard",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.rls_cls import (
    CoverageDashboardTab,
    MaskingPoliciesTab,
    PolicyPreviewTab,
    RowAccessPoliciesTab,
    TagBasedDDMTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "2_FGAC_Planner"
container = get_application_container()

st.markdown("### 🔐 FGAC Planner")
st.caption("Fine-Grained Access Control Configuration")

# Guide toggle button (Removed invalid `width="content"` argument)
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_rls_guide = not st.session_state.get("show_rls_guide", False)

show_guide = st.session_state.get("show_rls_guide", False)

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

# Map tab names to component instances
tab_components: Dict[str, TabComponent] = {
    "Row Access Policies (RLS)": RowAccessPoliciesTab(container),
    "Masking Policies (CLS)": MaskingPoliciesTab(container),
    "Tag-Based DDM": TagBasedDDMTab(container),
    "Policy Preview": PolicyPreviewTab(container),
    "Coverage Dashboard": CoverageDashboardTab(container),
}

# Dynamic rendering loop preventing index-out-of-range errors when tabs are hidden
render_visible_tabs(tabs, visible_tabs, tab_components)

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
    with guide_col:
        render_guide_sidebar("src/domain/documentation/guides/rls_cls_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🔐 **FGAC Planner** — Powered by InterLock
Comprehensive data protection through row and column-level security policies.
"""
)

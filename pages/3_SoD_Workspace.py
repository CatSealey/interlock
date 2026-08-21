"""
InterLock SoD Workspace - Segregation of Duties Management

This module identifies, tracks, and mitigates toxic combinations of permissions:
1. Conflict Matrix Modeler - Define conflicting role pairs with risk levels
2. Recursive Indirect Inheritance Graph Scanner - Detect direct & indirect violations
3. Break-Glass Justification & Temporary Vault - Approve exceptions with expiration
4. Pre-Flight Provisioning Interceptor - Block violation assignments at role grant time
"""

from __future__ import annotations

from typing import Dict

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "SoD Workspace",
    "tabs": [
        "Conflict Matrix",
        "Violation Scanner",
        "Break-Glass Exceptions",
        "Exception Audit",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.sod import (
    BreakGlassExceptionsTab,
    ConflictMatrixTab,
    ExceptionAuditTab,
    ViolationScannerTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "3_SoD_Workspace"
container = get_application_container()

st.markdown("### ⚖️ SoD Workspace")
st.caption("Segregation of Duties - Conflict Detection & Exception Management")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_sod_guide = not st.session_state.get("show_sod_guide", False)

show_guide = st.session_state.get("show_sod_guide", False)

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
    # Fixed: Correct PAGE_ID passed to fetch relevant visibility rules
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Component dictionary mapping
tab_components: Dict[str, TabComponent] = {
    "Conflict Matrix": ConflictMatrixTab(container),
    "Violation Scanner": ViolationScannerTab(container),
    "Break-Glass Exceptions": BreakGlassExceptionsTab(container),
    "Exception Audit": ExceptionAuditTab(container),
}

# Fixed: Map dynamically rendered tabs without index out-of-range errors
render_visible_tabs(tabs, visible_tabs, tab_components)

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
    with guide_col:
        render_guide_sidebar("src/domain/documentation/guides/sod_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
⚖️ **SoD Workspace** — Powered by InterLock
Prevents conflicting roles from being assigned to the same user.
"""
)

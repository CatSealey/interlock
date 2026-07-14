"""
InterLock SoD Workspace - Segregation of Duties Management

This module identifies, tracks, and mitigates toxic combinations of permissions:
1. Conflict Matrix Modeler - Define conflicting role pairs with risk levels
2. Recursive Indirect Inheritance Graph Scanner - Detect direct & indirect violations
3. Break-Glass Justification & Temporary Vault - Approve exceptions with expiration
4. Pre-Flight Provisioning Interceptor - Block violation assignments at role grant time
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.sod_components import (
    BreakGlassExceptionsTab,
    ConflictMatrixTab,
    ExceptionAuditTab,
    ViolationScannerTab,
)
from src.utils.mock_mode import is_mock_mode_enabled
from src.utils.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("⚖️ SoD Workspace")
st.caption("Segregation of Duties - Conflict Detection & Exception Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Guide toggle button
if st.button("📖 Guide", width="content", key="guide_btn"):
    st.session_state.show_sod_guide = not st.session_state.get("show_sod_guide", False)

# Create layout with guide on right if enabled
show_guide = st.session_state.get("show_sod_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
    tabs = st.tabs([
        "📋 Conflict Matrix",
        "🔍 Violation Scanner",
        "🔓 Break-Glass Exceptions",
        "✅ Exception Audit",
    ])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    ConflictMatrixTab(container).render()

with tabs[1]:
    ViolationScannerTab(container).render()

with tabs[2]:
    BreakGlassExceptionsTab(container).render()

with tabs[3]:
    ExceptionAuditTab(container).render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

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

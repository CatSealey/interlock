"""
InterLock RLS & CLS Planner - Row-Level & Column-Level Security

Implement comprehensive data protection through:
1. Row-Level Security (RLS) - Control which rows users can access
2. Column-Level Security (CLS) - Control which columns users can see
3. Tag-Based Dynamic Data Masking - Apply policies based on semantic tags
4. Policy Preview - Review generated SQL before deployment
5. Coverage Dashboard - Monitor protection across data assets
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.views.rls_cls import (
    CoverageDashboardTab,
    MaskingPoliciesTab,
    PolicyPreviewTab,
    RowAccessPoliciesTab,
    TagBasedDDMTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.markdown("### 🔐 RLS & CLS Planner")
st.caption("Row-Level & Column-Level Security Configuration")

# Show mode indicator

# Guide toggle button
if st.button("📖 Guide", width="content", key="guide_btn"):
    st.session_state.show_rls_guide = not st.session_state.get("show_rls_guide", False)

# Create layout with guide on right if enabled
show_guide = st.session_state.get("show_rls_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
    tabs = st.tabs([
        "📋 Row Access Policies (RLS)",
        "🎨 Masking Policies (CLS)",
        "🏷️ Tag-Based DDM",
        "📊 Policy Preview",
        "📈 Coverage Dashboard",
    ])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    RowAccessPoliciesTab(container).render()

with tabs[1]:
    MaskingPoliciesTab(container).render()

with tabs[2]:
    TagBasedDDMTab(container).render()

with tabs[3]:
    PolicyPreviewTab(container).render()

with tabs[4]:
    CoverageDashboardTab(container).render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

with guide_col:
    render_guide_sidebar("src/domain/documentation/guides/rls_cls_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🔐 **RLS & CLS Planner** — Powered by InterLock
Comprehensive data protection through row and column-level security policies.
"""
)

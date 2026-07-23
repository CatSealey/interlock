"""
Governance Templates, Compliance Documentation & Best Practices

Dynamic template generation, sector-specific guidance, access review programs, role registers,
change request workflows, compliance documentation, best practices library, training materials,
and comprehensive audit trail management.
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "📝 Governance Templates",
    "tabs": [
        "📖 Template Library",
        "🏢 Sector Guidance",
        "🔍 Access Review",
        "📖 Role Register",
        "📝 Change Requests",
        "🔐 Bespoke Approvals",
        "✅ Compliance Docs",
        "📚 Best Practices",
        "🎓 Training",
        "📋 Audit Trail",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.governance_templates import (
    AccessReviewTab,
    ApprovalsTab,
    AuditTrailTab,
    BestPracticesTab,
    ChangeRequestsTab,
    ComplianceDocsTab,
    RoleRegisterTab,
    SectorGuidanceTab,
    TemplateLibraryTab,
    TrainingTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "11_Governance_Templates"
container = get_application_container()

st.markdown("### 📚 Governance Templates & Compliance Documentation")
st.caption("Comprehensive template library, sector-specific guidance, compliance documentation, and audit trails")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_gov_templates_guide = not st.session_state.get("show_gov_templates_guide", False)

show_guide = st.session_state.get("show_gov_templates_guide", False)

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
    "📖 Template Library": TemplateLibraryTab(container),
    "🏢 Sector Guidance": SectorGuidanceTab(container),
    "🔍 Access Review": AccessReviewTab(container),
    "📖 Role Register": RoleRegisterTab(container),
    "📝 Change Requests": ChangeRequestsTab(container),
    "🔐 Bespoke Approvals": ApprovalsTab(container),
    "✅ Compliance Docs": ComplianceDocsTab(container),
    "📚 Best Practices": BestPracticesTab(container),
    "🎓 Training": TrainingTab(container),
    "📋 Audit Trail": AuditTrailTab(container),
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
        render_guide_sidebar("src/domain/documentation/guides/governance_templates_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
📚 **Governance Templates** — Component-based architecture
Comprehensive template library, sector-specific guidance, and compliance documentation.
"""
)

"""
InterLock Migration Studio & Legacy Environment Conversion

Complete legacy environment assessment, import, migration planning, execution, cleanup, and post-migration validation.
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🔄 Migration Studio",
    "tabs": [
        "📋 Assessment",
        "📥 Import & Normalize",
        "📝 Plan & Dry Run",
        "🚀 Staged Execution",
        "🧹 Cleanup",
        "🏢 Sector-Specific",
        "✅ Post-Migration",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.migration import (
    AssessmentTab,
    CleanupTab,
    ImportNormalizeTab,
    PlanDryRunTab,
    PostMigrationTab,
    SectorSpecificTab,
    StagedExecutionTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "10_Migration_Studio"
container = get_application_container()

st.markdown("### 🔄 Migration Studio & Legacy Environment Conversion")
st.caption("Complete migration from legacy RBAC systems to InterLock governance model")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_migration_guide = not st.session_state.get("show_migration_guide", False)

show_guide = st.session_state.get("show_migration_guide", False)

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
    "📋 Assessment": AssessmentTab(container),
    "📥 Import & Normalize": ImportNormalizeTab(container),
    "📋 Plan & Dry Run": PlanDryRunTab(container),
    "🚀 Staged Execution": StagedExecutionTab(container),
    "🧹 Cleanup": CleanupTab(container),
    "🏢 Sector-Specific": SectorSpecificTab(container),
    "✅ Post-Migration": PostMigrationTab(container),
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
        render_guide_sidebar("src/domain/documentation/guides/migration_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🔄 **Migration Studio** — Complete legacy environment conversion
Execute safe, phased migrations with comprehensive validation at each stage.
"""
)

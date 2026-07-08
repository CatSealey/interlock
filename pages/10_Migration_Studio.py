"""
InterLock Migration Studio & Legacy Environment Conversion

Complete legacy environment assessment, import, migration planning, execution, cleanup, and post-migration validation.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.migration_components import (
    AssessmentTab,
    CleanupTab,
    ImportNormalizeTab,
    PlanDryRunTab,
    PostMigrationTab,
    SectorSpecificTab,
    StagedExecutionTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Migration Studio",
    page_icon="🔄",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("🔄 Migration Studio & Legacy Environment Conversion")
st.caption("Complete migration from legacy RBAC systems to InterLock governance model")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "📋 Assessment",
    "📥 Import & Normalize",
    "📋 Plan & Dry Run",
    "🚀 Staged Execution",
    "🧹 Cleanup",
    "🏢 Sector-Specific",
    "✅ Post-Migration",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    AssessmentTab(container).render()

with tabs[1]:
    ImportNormalizeTab(container).render()

with tabs[2]:
    PlanDryRunTab(container).render()

with tabs[3]:
    StagedExecutionTab(container).render()

with tabs[4]:
    CleanupTab(container).render()

with tabs[5]:
    SectorSpecificTab(container).render()

with tabs[6]:
    PostMigrationTab(container).render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("""
🔄 **Migration Studio** — Complete legacy environment conversion
Execute safe, phased migrations with comprehensive validation at each stage.
""")

"""
Governance Templates, Compliance Documentation & Best Practices
Dynamic template generation, sector-specific guidance, access review programs, role registers,
change request workflows, compliance documentation, best practices library, training materials,
and comprehensive audit trail management.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.governance_templates_components import (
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
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Governance Templates",
    page_icon="📚",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("📚 Governance Templates & Compliance Documentation")
st.caption("Comprehensive template library, sector-specific guidance, compliance documentation, and audit trails")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "📖 Template Library",
    "🏢 Sector Guidance",
    "🔍 Access Review",
    "📖 Role Register",
    "📝 Change Requests",
    "🔐 Bespoke Approvals",
    "✅ Compliance Docs",
    "📚 Best Practices",
    "🎓 Training",
    "📋 Audit Trail"
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    TemplateLibraryTab(container).render()

with tabs[1]:
    SectorGuidanceTab(container).render()

with tabs[2]:
    AccessReviewTab(container).render()

with tabs[3]:
    RoleRegisterTab(container).render()

with tabs[4]:
    ChangeRequestsTab(container).render()

with tabs[5]:
    ApprovalsTab(container).render()

with tabs[6]:
    ComplianceDocsTab(container).render()

with tabs[7]:
    BestPracticesTab(container).render()

with tabs[8]:
    TrainingTab(container).render()

with tabs[9]:
    AuditTrailTab(container).render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("""
📚 **Governance Templates** — Component-based architecture
Comprehensive template library, sector-specific guidance, and compliance documentation.
""")

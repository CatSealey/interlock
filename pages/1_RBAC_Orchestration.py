"""
InterLock RBAC Orchestration - Complete Role Lifecycle Management

This module handles the complete lifecycle of Role-Based Access Control (RBAC):
1. Unified Lifecycle Provisioning - Create roles with naming rules and inheritance
2. User-to-Role Assignment & Offboarding - Assign/revoke roles with expiration
3. Live Role Mutation Studio - Modify existing role permissions
4. Baseline Reconciliation & Auditing - Detect drift vs actual Snowflake state
5. Autonomous Auto-Revoke & Guardrails - Auto-fix drift with safety guardrails
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.rbac_components import (
    AutoRevokeGuardrailsTab,
    HierarchyDiagramTab,
    LifecycleProvisioningTab,
    QuickStartTemplatesTab,
    ReconciliationDriftTab,
    RoleMutationStudioTab,
)
from src.utils.mock_mode import is_mock_mode_enabled
from utils.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("👤 RBAC Orchestration")
st.caption("Complete Role-Based Access Control Lifecycle Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Guide toggle button
if st.button("📖 Guide", width="content", key="guide_btn"):
    st.session_state.show_rbac_guide = not st.session_state.get("show_rbac_guide", False)

# ============================================================================
# LAYOUT WITH GUIDE SIDEBAR
# ============================================================================

show_guide = st.session_state.get("show_rbac_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
    tabs = st.tabs(
        [
            "📦 Quick Start Templates",
            "🚀 Lifecycle Provisioning",
            "🌳 Role Hierarchy Diagram",
            "🔧 Role Mutation Studio",
            "📊 Reconciliation & Drift",
            "⚙️ Auto-Revoke & Guardrails",
        ]
    )

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    QuickStartTemplatesTab(container).render()

with tabs[1]:
    LifecycleProvisioningTab(container).render()

with tabs[2]:
    HierarchyDiagramTab(container).render()

with tabs[3]:
    RoleMutationStudioTab(container).render()

with tabs[4]:
    ReconciliationDriftTab(container).render()

with tabs[5]:
    AutoRevokeGuardrailsTab(container).render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

with guide_col:
    render_guide_sidebar("src/domain/documentation/guides/rbac_governance_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🛡️ **RBAC Orchestration** — Powered by InterLock
All operations are logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
"""
)

"""
InterLock RBAC Orchestration - Complete Role Lifecycle Management

This module handles the complete lifecycle of Role-Based Access Control (RBAC):
1. Unified Lifecycle Provisioning - Create roles with naming rules and inheritance
2. User-to-Role Assignment & Offboarding - Assign/revoke roles with expiration
3. Live Role Mutation Studio - Modify existing role permissions
4. Baseline Reconciliation & Auditing - Detect drift vs actual Snowflake state
5. Autonomous Auto-Revoke & Guardrails - Auto-fix drift with safety guardrails
"""

from __future__ import annotations

import logging

from typing import Dict

import streamlit as st
from src.application.container import get_application_container
from src.presentation.views.rbac import (
    AutoRevokeGuardrailsTab,
    HierarchyDiagramTab,
    LifecycleProvisioningTab,
    QuickStartTemplatesTab,
    ReconciliationDriftTab,
    RoleMutationStudioTab,
    DatabaseRoleGovernanceTab,
)
from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs
from src.utils.ui.tab_visibility_helper import create_visible_tabs
from src.utils.platform.guide_renderer import render_guide_sidebar

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "RBAC Orchestration",
    "tabs": [
        "Account Roles",
        "Quick Start Templates",
        "Database Roles",
        "Lifecycle Provisioning",
        "Role Mutation Studio",
        "Reconciliation & Drift",
        "Auto-Revoke & Guardrails",
    ],
}

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

# Use force_refresh if requested via query param (helps resolve stale container issues)
force_refresh = (st.query_params.get("refresh_container") == "true" or
                 st.session_state.get("refresh_container") is True)
container = get_application_container(force_refresh=force_refresh)

if force_refresh:
    # Clear the triggers
    if "refresh_container" in st.session_state:
        st.session_state["refresh_container"] = False
    if "refresh_container" in st.query_params:
        st.query_params.pop("refresh_container")
    st.toast("Application container refreshed!")

st.markdown("### 👤 RBAC Orchestration")
st.caption("Complete Role-Based Access Control Lifecycle Management")

# Show mode indicator

# Guide toggle button
PAGE_ID = "1_RBAC_Orchestration"

if st.button("📖 Guide", width="content", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_rbac_guide = not st.session_state.get("show_rbac_guide", False)

# ============================================================================
# LAYOUT WITH GUIDE SIDEBAR
# ============================================================================

show_guide = st.session_state.get("show_rbac_guide", False)

# Create responsive columns - full width if guide hidden, 60/40 if shown
guide_col = None
if show_guide:
    main_col, guide_col = st.columns([0.6, 0.4], gap="small")
else:
    main_col = st.container()

# Create tabs in left column using PAGE_METADATA directly
with main_col:
    # Use PAGE_METADATA["tabs"] instead of hardcoding all_tabs
    tabs, visible_tabs = create_visible_tabs("1_RBAC_Orchestration", PAGE_METADATA["tabs"])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

# Map tab names to components
tab_components: Dict[str, TabComponent] = {
    "Account Roles": HierarchyDiagramTab(container),
    "Quick Start Templates": QuickStartTemplatesTab(container),
    "Database Roles": DatabaseRoleGovernanceTab(container),
    "Lifecycle Provisioning": LifecycleProvisioningTab(container),
    "Role Mutation Studio": RoleMutationStudioTab(container),
    "Reconciliation & Drift": ReconciliationDriftTab(container),
    "Auto-Revoke & Guardrails": AutoRevokeGuardrailsTab(container),
}

# Render visible tabs only
render_visible_tabs(tabs, visible_tabs, tab_components)

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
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

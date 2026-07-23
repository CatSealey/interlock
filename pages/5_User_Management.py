"""
InterLock User Lifecycle & Identity Management

This module manages the complete user lifecycle across 5 distinct user types:
1. User Type Support & Provisioning - 5 user types with different workflows
2. User Deprovisioning & Offboarding Portal - One-click offboarding with checklist
3. Authentication Policy Assignment - 4 policy types with compliance tracking
4. Network Policy & Access Restriction Management - 5 policy types with validation
5. Credential Management & Rotation - Key pairs, PAT tokens, SCIM tokens
6. Contractor & Partner Access Management - Time-based access with auto-revocation
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "👥 User Management",
    "tabs": [
        "➕ User Provisioning",
        "👥 Role Assignment",
        "➖ User Offboarding",
        "🔐 Authentication Policies",
        "🌐 Network Policies",
        "🔑 Credentials",
        "👔 Partner Access",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.user_management import (
    AuthPoliciesTab,
    CredentialsTab,
    NetworkPoliciesTab,
    PartnerAccessTab,
    RoleAssignmentTab,
    UserOffboardingTab,
    UserProvisioningTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "5_User_Management"
container = get_application_container()

st.markdown("### 👥 User Management")
st.caption("Complete User Lifecycle & Identity Management")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_user_mgmt_guide = not st.session_state.get("show_user_mgmt_guide", False)

show_guide = st.session_state.get("show_user_mgmt_guide", False)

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
tab_components = {
    "➕ User Provisioning": UserProvisioningTab(container),
    "🔐 Role Assignment": RoleAssignmentTab(container),
    "➖ User Offboarding": UserOffboardingTab(container),
    "🔐 Authentication Policies": AuthPoliciesTab(container),
    "🌐 Network Policies": NetworkPoliciesTab(container),
    "🔑 Credentials": CredentialsTab(container),
    "👔 Partner Access": PartnerAccessTab(container),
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
        render_guide_sidebar("src/domain/documentation/guides/user_management_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
👥 **User Management** — Powered by InterLock
Complete lifecycle management with automatic compliance tracking.
"""
)
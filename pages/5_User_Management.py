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

from __future__ import annotations

from typing import Dict

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "User Management",
    "tabs": [
        "User Provisioning",
        "Role & SoD Assignment",
        "User Offboarding",
        "Credentials & Tokens",
        "Partner & Contractor Access",
        "Service Accounts",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.user_management import (
    CredentialsTab,
    ServiceAccountsTab,
    PartnerAccessTab,
    RoleAssignmentTab,
    UserOffboardingTab,
    UserProvisioningTab,
)
from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "5_User_Management"
container = get_application_container()

st.markdown("### 👥 User Management")
st.caption("Complete User Lifecycle & Identity Management")

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map tab names to component instances
tab_components: Dict[str, TabComponent] = {
    "User Provisioning": UserProvisioningTab(container),
    "Role & SoD Assignment": RoleAssignmentTab(container),
    "User Offboarding": UserOffboardingTab(container),
    "Credentials & Tokens": CredentialsTab(container),
    "Partner & Contractor Access": PartnerAccessTab(container),
    "Service Accounts": ServiceAccountsTab(container),
}

# Dynamic rendering loop preventing index errors when tabs are hidden in settings
render_visible_tabs(tabs, visible_tabs, tab_components)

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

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

from src.application.container import get_application_container
from src.presentation.user_management_components import (
    AuthPoliciesTab,
    CredentialsTab,
    NetworkPoliciesTab,
    PartnerAccessTab,
    RoleAssignmentTab,
    UserOffboardingTab,
    UserProvisioningTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("👥 User Management")
st.caption("Complete User Lifecycle & Identity Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "➕ User Provisioning",
    "🔐 Role Assignment",
    "➖ User Offboarding",
    "🔐 Authentication Policies",
    "🌐 Network Policies",
    "🔑 Credentials",
    "👔 Partner Access",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    UserProvisioningTab(container).render()

with tabs[1]:
    RoleAssignmentTab(container).render()

with tabs[2]:
    UserOffboardingTab(container).render()

with tabs[3]:
    AuthPoliciesTab(container).render()

with tabs[4]:
    NetworkPoliciesTab(container).render()

with tabs[5]:
    CredentialsTab(container).render()

with tabs[6]:
    PartnerAccessTab(container).render()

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

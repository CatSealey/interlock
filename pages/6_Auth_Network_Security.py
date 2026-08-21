"""
InterLock Authentication & Network Security Policies

Manages authentication and network policies as composable security controls:
1. Authentication Policy Orchestration - 4 policy types with configuration
2. Network Policy Builder & Orchestration - 5 policy types with validation
3. Combined Security Model - Auth + Network contexts
4. Authentication Policy Compliance & Migration - Compliance tracking and workflows
5. Testing & Validation - Policy simulation and edge case testing
6. MFA Management & Enforcement - MFA enrollment and compliance
"""

from __future__ import annotations

from typing import Dict

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "Auth & Network Security",
    "tabs": [
        "Network Explorer",
        "Authentication",
        "Auth Policies",
        "Network Policies",
        "Compliance",
        "Audit",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.auth_network import (
    AuditTab,
    AuthenticationTab,
    ComplianceTab,
    NetworkPoliciesTab,
    UserAuthPoliciesTab,
    UserNetworkPoliciesTab,
)
from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "6_Auth_Network_Security"
container = get_application_container()

st.markdown("### 🔐 Authentication & Network Security Policies")
st.caption("Composable Security Controls for Enterprise Access Management")

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map metadata tab names to component instances
tab_components: Dict[str, TabComponent] = {
    "Network Explorer": NetworkPoliciesTab(container),
    "Authentication": AuthenticationTab(container),
    "Auth Policies": UserAuthPoliciesTab(container),
    "Network Policies": UserNetworkPoliciesTab(container),
    "Compliance": ComplianceTab(container),
    "Audit": AuditTab(container),
}

# Dynamic rendering loop avoiding index out-of-range errors when tabs are hidden in settings
render_visible_tabs(tabs, visible_tabs, tab_components)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🔐 **Auth & Network Security** — Composable Security Controls
All policy changes logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
"""
)

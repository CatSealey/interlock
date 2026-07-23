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

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🌐 Auth & Network Security",
    "tabs": [
        "🌐 Network Policies",
        "🔐 Authentication",
        "✅ Compliance",
        "📋 Audit",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.auth_network import (
    AuditTab,
    AuthenticationTab,
    ComplianceTab,
    NetworkPoliciesTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "6_Auth_Network_Security"
container = get_application_container()

st.markdown("### 🔐 Authentication & Network Security Policies")
st.caption("Composable Security Controls for Enterprise Access Management")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_auth_network_guide = not st.session_state.get("show_auth_network_guide", False)

show_guide = st.session_state.get("show_auth_network_guide", False)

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
    "🌐 Network Policies": NetworkPoliciesTab(container),
    "🔐 Authentication": AuthenticationTab(container),
    "✅ Compliance": ComplianceTab(container),
    "📋 Audit": AuditTab(container),
}

# Dynamic rendering loop avoiding index out-of-range errors when tabs are hidden in settings
for tab_container, tab_name in zip(tabs, visible_tabs):
    with tab_container:
        if tab_name in tab_components:
            tab_components[tab_name].render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
    with guide_col:
        render_guide_sidebar("src/domain/documentation/guides/auth_network_guide.md", show_guide)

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

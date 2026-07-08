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

from src.application.container import get_application_container
from src.presentation.auth_network_components import (
    AuditTab,
    AuthenticationTab,
    ComplianceTab,
    NetworkPoliciesTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Auth & Network Security",
    page_icon="🔐",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("🔐 Authentication & Network Security Policies")
st.caption("Composable Security Controls for Enterprise Access Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "🔑 Auth Policies",
    "🌐 Network Policies",
    "🎯 Security Contexts & Testing",
    "✅ Compliance & MFA",
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    AuthenticationTab(container).render()

with tabs[1]:
    NetworkPoliciesTab(container).render()

with tabs[2]:
    AuditTab(container).render()

with tabs[3]:
    ComplianceTab(container).render()

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🔐 **Auth & Network Security** — Composable Security Controls
All policy changes logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
""")

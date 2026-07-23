"""
InterLock External Integrations Framework

This module provides secure credential management and integration setup for 11+ external systems:
1. Notification System Integrations - Slack, Teams, Email
2. Data Tool Integrations - dbt, Tableau, Matillion, Looker
3. Identity Provider Integrations - Azure Entra, Okta, SAML, SCIM
4. Webhook & Custom Integration Support - Custom webhooks with event triggers
5. Credential Storage & Rotation - Encrypted CREDENTIALS_VAULT with expiration tracking
6. Private Key & Certificate Management - RSA key pairs and TLS certificates
7. Network Rules & External Access - Port/protocol restrictions and whitelisting
8. Integration Testing & Validation - Connection testing and credential validation
9. Integration Configuration UI - Setup wizards for all integration types
10. Integration Audit & Logging - Complete audit trail of all integration activity
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🔗 External Integrations",
    "tabs": [
        "🔔 Notifications",
        "📊 Data Tools",
        "🔐 Identity Providers",
        "🪝 Custom Webhooks",
        "🔑 Credentials",
        "📜 Keys & Certificates",
        "🌐 Network Rules",
        "✅ Testing",
        "⚙️ Configuration",
        "📋 Audit Log",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.integrations import (
    AuditLogTab,
    ConfigurationTab,
    CredentialsTab,
    CustomWebhooksTab,
    DataToolsTab,
    IdentityProvidersTab,
    KeysCertsTab,
    NetworkRulesTab,
    NotificationsTab,
    TestingTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "8_External_Integrations"
container = get_application_container()

st.markdown("### 🔗 External Integrations Framework")
st.caption("Secure credential management and integration setup for 11+ external systems")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_integrations_guide = not st.session_state.get("show_integrations_guide", False)

show_guide = st.session_state.get("show_integrations_guide", False)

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
    "🔔 Notifications": NotificationsTab(container),
    "📊 Data Tools": DataToolsTab(container),
    "🔐 Identity Providers": IdentityProvidersTab(container),
    "🪝 Custom Webhooks": CustomWebhooksTab(container),
    "🔑 Credentials": CredentialsTab(container),
    "📜 Keys & Certificates": KeysCertsTab(container),
    "🌐 Network Rules": NetworkRulesTab(container),
    "✅ Testing": TestingTab(container),
    "⚙️ Configuration": ConfigurationTab(container),
    "📋 Audit Log": AuditLogTab(container),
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
        render_guide_sidebar("src/domain/documentation/guides/integrations_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🔗 **External Integrations Framework** — Secure credential management for 11+ external systems
All integration activity logged to GOVERNANCE_AUDIT_LOG. Credentials encrypted in CREDENTIALS_VAULT.
"""
)

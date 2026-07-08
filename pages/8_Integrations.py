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

from src.application.container import get_application_container
from src.presentation.integrations_components import (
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
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="External Integrations",
    page_icon="🔗",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("🔗 External Integrations Framework")
st.caption("Secure credential management and integration setup for 11+ external systems")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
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
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    NotificationsTab(container).render()

with tabs[1]:
    DataToolsTab(container).render()

with tabs[2]:
    IdentityProvidersTab(container).render()

with tabs[3]:
    CustomWebhooksTab(container).render()

with tabs[4]:
    CredentialsTab(container).render()

with tabs[5]:
    KeysCertsTab(container).render()

with tabs[6]:
    NetworkRulesTab(container).render()

with tabs[7]:
    TestingTab(container).render()

with tabs[8]:
    ConfigurationTab(container).render()

with tabs[9]:
    AuditLogTab(container).render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("""
🔗 **External Integrations Framework** — Secure credential management for 11+ external systems
All integration activity logged to GOVERNANCE_AUDIT_LOG. Credentials encrypted in CREDENTIALS_VAULT.
""")

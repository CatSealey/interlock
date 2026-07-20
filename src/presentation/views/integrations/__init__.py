"""Integrations page components"""

from src.presentation.views.integrations.notifications import NotificationsTab
from src.presentation.views.integrations.data_tools import DataToolsTab
from src.presentation.views.integrations.identity_providers import IdentityProvidersTab
from src.presentation.views.integrations.custom_webhooks import CustomWebhooksTab
from src.presentation.views.integrations.credentials import CredentialsTab
from src.presentation.views.integrations.keys_certs import KeysCertsTab
from src.presentation.views.integrations.network_rules import NetworkRulesTab
from src.presentation.views.integrations.testing import TestingTab
from src.presentation.views.integrations.configuration import ConfigurationTab
from src.presentation.views.integrations.audit_log import AuditLogTab

__all__ = [
    "NotificationsTab",
    "DataToolsTab",
    "IdentityProvidersTab",
    "CustomWebhooksTab",
    "CredentialsTab",
    "KeysCertsTab",
    "NetworkRulesTab",
    "TestingTab",
    "ConfigurationTab",
    "AuditLogTab",
]

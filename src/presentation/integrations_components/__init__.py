"""Integrations page components"""

from src.presentation.integrations_components.notifications import NotificationsTab
from src.presentation.integrations_components.data_tools import DataToolsTab
from src.presentation.integrations_components.identity_providers import IdentityProvidersTab
from src.presentation.integrations_components.custom_webhooks import CustomWebhooksTab
from src.presentation.integrations_components.credentials import CredentialsTab
from src.presentation.integrations_components.keys_certs import KeysCertsTab
from src.presentation.integrations_components.network_rules import NetworkRulesTab
from src.presentation.integrations_components.testing import TestingTab
from src.presentation.integrations_components.configuration import ConfigurationTab
from src.presentation.integrations_components.audit_log import AuditLogTab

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

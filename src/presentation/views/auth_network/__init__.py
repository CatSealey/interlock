"""Auth Network Security page components"""

from src.presentation.views.auth_network.network_policies import NetworkPoliciesTab
from src.presentation.views.auth_network.authentication import AuthenticationTab
from src.presentation.views.auth_network.compliance import ComplianceTab
from src.presentation.views.auth_network.audit import AuditTab
from src.presentation.views.auth_network.user_auth_policies import UserAuthPoliciesTab
from src.presentation.views.auth_network.user_network_policies import UserNetworkPoliciesTab

__all__ = [
    "NetworkPoliciesTab",
    "AuthenticationTab",
    "ComplianceTab",
    "AuditTab",
    "UserAuthPoliciesTab",
    "UserNetworkPoliciesTab",
]

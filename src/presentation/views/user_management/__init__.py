"""User Management page components"""

from src.presentation.views.user_management.user_provisioning import UserProvisioningTab
from src.presentation.views.user_management.role_assignment import RoleAssignmentTab
from src.presentation.views.user_management.user_offboarding import UserOffboardingTab
from src.presentation.views.user_management.auth_policies import AuthPoliciesTab
from src.presentation.views.user_management.network_policies import NetworkPoliciesTab
from src.presentation.views.user_management.credentials import CredentialsTab
from src.presentation.views.user_management.partner_access import PartnerAccessTab

__all__ = [
    "UserProvisioningTab",
    "RoleAssignmentTab",
    "UserOffboardingTab",
    "AuthPoliciesTab",
    "NetworkPoliciesTab",
    "CredentialsTab",
    "PartnerAccessTab",
]

"""User Management page components"""

from src.presentation.user_management_components.user_provisioning import UserProvisioningTab
from src.presentation.user_management_components.role_assignment import RoleAssignmentTab
from src.presentation.user_management_components.user_offboarding import UserOffboardingTab
from src.presentation.user_management_components.auth_policies import AuthPoliciesTab
from src.presentation.user_management_components.network_policies import NetworkPoliciesTab
from src.presentation.user_management_components.credentials import CredentialsTab
from src.presentation.user_management_components.partner_access import PartnerAccessTab

__all__ = [
    "UserProvisioningTab",
    "RoleAssignmentTab",
    "UserOffboardingTab",
    "AuthPoliciesTab",
    "NetworkPoliciesTab",
    "CredentialsTab",
    "PartnerAccessTab",
]

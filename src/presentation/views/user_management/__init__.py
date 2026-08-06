"""User Management page components"""

from src.presentation.views.user_management.user_provisioning import UserProvisioningTab
from src.presentation.views.user_management.role_assignment import RoleAssignmentTab
from src.presentation.views.user_management.user_offboarding import UserOffboardingTab
from src.presentation.views.user_management.credentials import CredentialsTab
from src.presentation.views.user_management.partner_access import PartnerAccessTab
from src.presentation.views.user_management.service_accounts import ServiceAccountsTab

__all__ = [
    "UserProvisioningTab",
    "RoleAssignmentTab",
    "UserOffboardingTab",
    "CredentialsTab",
    "PartnerAccessTab",
    "ServiceAccountsTab",
]

"""User data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import Any, List, Dict, Union
from src.ui.components.core.abstractions.transformer import TableDataTransformer
from src.domain.contracts.user import UserDTO, AuthPolicyDTO



class UserTransformer(TableDataTransformer):
    """Transform users to table data."""

    def transform(self, users: Union[List[UserDTO], UserDTO]) -> List[Dict[str, str]]:
        """Convert users to table format."""
        users = users if isinstance(users, list) else [users]
        return [
            {
                "👤 User Name": user.user_name,
                "📧 Email": user.email or "—",
                "🏷️ Type": user.user_type.replace("_", " "),
                "📝 Display Name": user.display_name or "—",
                "✅ Status": "Enabled" if user.is_enabled else "Disabled",
                "🕐 Last Login": user.last_login or "—",
            }
            for user in users
        ]


class AuthPolicyTransformer(TableDataTransformer):
    """Transform authentication policies to table data."""

    def transform(self, policies: Union[List[AuthPolicyDTO], AuthPolicyDTO]) -> List[Dict[str, str]]:
        """Convert policies to table format."""
        policies = policies if isinstance(policies, list) else [policies]
        return [
            {
                "👤 User": policy.user_name,
                "📋 Policy Type": policy.policy_type.replace("_", " "),
                "🔒 Security": self._format_security(policy),
                "✅ Status": "Active" if policy.is_active else "Inactive",
                "📝 Description": policy.description or "—",
            }
            for policy in policies
        ]

    @staticmethod
    def _format_security(policy: AuthPolicyDTO) -> str:
        """Format security requirements as a string."""
        security: List[str] = []
        if policy.requires_mfa:
            security.append("MFA")
        if policy.requires_sso:
            security.append("SSO")
        if policy.ip_restricted:
            security.append("IP-Restricted")
        return ", ".join(security) if security else "—"

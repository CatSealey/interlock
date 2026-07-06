"""User data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import List, Dict, Union
from src.domain.contracts.user import UserDTO, AuthPolicyDTO


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: Union[List[UserDTO], List[AuthPolicyDTO]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class UserTransformer(TableDataTransformer):
    """Transform users to table data."""

    def transform(self, items: Union[List[UserDTO], UserDTO]) -> List[Dict[str, str]]:
        """Convert users to table format."""
        users = items if isinstance(items, list) else [items]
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

    def transform(self, items: Union[List[AuthPolicyDTO], AuthPolicyDTO]) -> List[Dict[str, str]]:
        """Convert policies to table format."""
        policies = items if isinstance(items, list) else [items]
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

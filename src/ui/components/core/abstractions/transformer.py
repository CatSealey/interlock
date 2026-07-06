"""Data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import Any, List, Dict, TypeVar, Union
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
)

T = TypeVar('T')


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: Union[List[T], Dict]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class NetworkPolicyTransformer(TableDataTransformer):
    """Transform network policies to table data."""

    def transform(self, policies: List[NetworkPolicyDTO]) -> List[Dict[str, str]]:
        """Convert policies to table format."""
        return [
            {
                "🔒 Policy ID": policy.policy_id,
                "📋 Name": policy.policy_name,
                "🎯 Type": policy.policy_type,
                "✅ Enabled": "Yes" if policy.is_enabled else "No",
                "📝 Description": policy.description or "—",
                "👤 Created By": policy.created_by or "—",
            }
            for policy in policies
        ]


class AuthenticationPolicyTransformer(TableDataTransformer):
    """Transform authentication policies to table data."""

    def transform(self, policies: List[AuthenticationPolicyDTO]) -> List[Dict[str, str]]:
        """Convert policies to table format."""
        return [
            {
                "🔐 Policy ID": policy.policy_id,
                "📋 Name": policy.policy_name,
                "✅ Enabled": "Yes" if policy.is_enabled else "No",
                "🔒 MFA Required": "Yes" if policy.requires_mfa else "No",
                "🌐 SSO Required": "Yes" if policy.requires_sso else "No",
                "🗺️ IP Restricted": "Yes" if policy.ip_restricted else "No",
                "📝 Methods": ", ".join(policy.allowed_auth_methods or []),
                "👤 Created By": policy.created_by or "—",
            }
            for policy in policies
        ]


class ComplianceRuleTransformer(TableDataTransformer):
    """Transform compliance rules to table data."""

    def transform(self, rules: List[ComplianceRuleDTO]) -> List[Dict[str, str]]:
        """Convert rules to table format."""
        return [
            {
                "📋 Rule ID": rule.rule_id,
                "📝 Name": rule.rule_name,
                "🎯 Severity": rule.severity,
                "✅ Mandatory": "Yes" if rule.is_mandatory else "No",
                "📖 Description": rule.description or "—",
            }
            for rule in rules
        ]


class ComplianceScoreTransformer(TableDataTransformer):
    """Transform compliance scores to table data."""

    def transform(self, scores: Dict[str, float]) -> List[Dict[str, Any]]:
        """Convert scores to table format."""
        return [
            {"Framework": fw, "Score": score}
            for fw, score in scores.items()
        ]

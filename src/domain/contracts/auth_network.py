"""Auth/Network Security contracts - Interfaces and DTOs"""

from typing import Any, Protocol, List, Optional, Union
from dataclasses import dataclass, field


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass(frozen=True)
class NetworkPolicyDTO:
    """DTO for network security policy"""
    policy_id: str
    policy_name: str
    policy_type: str
    description: Optional[str] = None
    is_enabled: bool = True
    ip_whitelist_entries: List[str] = field(default_factory=list)
    vpc_rules: List[str] = field(default_factory=list)
    created_by: Optional[str] = None


@dataclass(frozen=True)
class AuthenticationPolicyDTO:
    """DTO for authentication policy"""
    policy_id: str
    policy_name: str
    description: Optional[str] = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: List[str] = field(default_factory=list)
    created_by: Optional[str] = None
    is_enabled: bool = True


@dataclass(frozen=True)
class ComplianceRuleDTO:
    """DTO for compliance rule"""
    rule_id: str
    rule_name: str
    framework: str
    description: Optional[str] = None
    validation_criteria: Optional[str] = None
    remediation_steps: Optional[str] = None
    severity: str = "MEDIUM"
    is_mandatory: bool = True


@dataclass(frozen=True)
class ComplianceValidationDTO:
    """DTO for compliance validation result"""
    validation_id: str
    is_compliant: bool
    compliance_score: float
    framework: str
    failed_rules: List[str] = field(default_factory=list)
    passed_rules: List[str] = field(default_factory=list)
    remediation_required: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class IPWhitelistEntryDTO:
    """DTO for IP whitelist entry"""
    entry_id: str
    ip_address: str
    cidr_notation: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    approved_by: Optional[str] = None
    is_active: bool = True


# ============================================================================
# REPOSITORY PROTOCOLS (contracts)
# ============================================================================

class AuthNetworkSecurityRepository(Protocol):
    """
    Repository protocol for auth/network security policies.

    Contract for persistence operations.
    """

    def save(self, policy: Union[NetworkPolicyDTO, AuthenticationPolicyDTO]) -> Union[NetworkPolicyDTO, AuthenticationPolicyDTO]:
        """Persist policy (network or authentication)"""
        ...

    def find_all(self) -> List[Union[NetworkPolicyDTO, AuthenticationPolicyDTO]]:
        """Retrieve all policies"""
        ...

    def find_by_id(self, policy_id: str) -> Optional[Union[NetworkPolicyDTO, AuthenticationPolicyDTO]]:
        """Retrieve policy by ID"""
        ...

    def delete(self, policy_id: str) -> bool:
        """Delete policy by ID"""
        ...

    def find_compliance_rules(self, framework: str) -> List[ComplianceRuleDTO]:
        """Retrieve compliance rules for framework"""
        ...

    def find_all_network_policies(self) -> List[NetworkPolicyDTO]:
        """Retrieve all network policies"""
        ...

    def find_network_policy_by_id(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Retrieve network policy by ID"""
        ...

    def find_all_authentication_policies(self) -> List[AuthenticationPolicyDTO]:
        """Retrieve all authentication policies"""
        ...

    def find_authentication_policy_by_id(self, policy_id: str) -> Optional[AuthenticationPolicyDTO]:
        """Retrieve authentication policy by ID"""
        ...


class IPWhitelistRepository(Protocol):
    """Repository protocol for IP whitelist entries"""

    def save(self, entry: IPWhitelistEntryDTO) -> IPWhitelistEntryDTO:
        """Persist IP whitelist entry"""
        ...

    def find_all(self) -> List[IPWhitelistEntryDTO]:
        """Retrieve all IP entries"""
        ...

    def find_by_id(self, entry_id: str) -> Optional[IPWhitelistEntryDTO]:
        """Retrieve entry by ID"""
        ...

    def find_by_ip(self, ip_address: str) -> Optional[IPWhitelistEntryDTO]:
        """Retrieve entry by IP address"""
        ...

    def delete(self, entry_id: str) -> bool:
        """Delete entry by ID"""
        ...


# ============================================================================
# VALIDATOR PROTOCOLS (contracts)
# ============================================================================

class AuthNetworkValidator(Protocol):
    """Validator protocol for auth/network security"""

    def validate_network_policy(self, policy: NetworkPolicyDTO) -> List[str]:
        """Validate network security policy business rules"""
        ...

    def validate_auth_policy(self, policy: AuthenticationPolicyDTO) -> List[str]:
        """Validate authentication policy business rules"""
        ...

    def validate_compliance_rule(self, rule: ComplianceRuleDTO) -> List[str]:
        """Validate compliance rule business rules"""
        ...

    def validate_policies_for_compliance(
        self, policies: List[NetworkPolicyDTO]
    ) -> List[str]:
        """Validate policies for compliance readiness"""
        ...

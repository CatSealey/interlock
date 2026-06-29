"""Auth/Network Security contracts - Interfaces and DTOs"""

from typing import Protocol, List, Optional
from dataclasses import dataclass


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
    ip_whitelist_entries: List[str] = None
    vpc_rules: List[str] = None
    created_by: Optional[str] = None

    def __post_init__(self):
        if self.ip_whitelist_entries is None:
            object.__setattr__(self, 'ip_whitelist_entries', [])
        if self.vpc_rules is None:
            object.__setattr__(self, 'vpc_rules', [])


@dataclass(frozen=True)
class AuthenticationPolicyDTO:
    """DTO for authentication policy"""
    policy_id: str
    policy_name: str
    description: Optional[str] = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: List[str] = None
    created_by: Optional[str] = None
    is_enabled: bool = True

    def __post_init__(self):
        if self.allowed_auth_methods is None:
            object.__setattr__(self, 'allowed_auth_methods', [])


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
    failed_rules: List[str] = None
    passed_rules: List[str] = None
    remediation_required: List[str] = None

    def __post_init__(self):
        if self.failed_rules is None:
            object.__setattr__(self, 'failed_rules', [])
        if self.passed_rules is None:
            object.__setattr__(self, 'passed_rules', [])
        if self.remediation_required is None:
            object.__setattr__(self, 'remediation_required', [])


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

    def save(self, policy) -> any:
        """Persist policy (network or authentication)"""
        ...

    def find_all(self) -> List:
        """Retrieve all policies"""
        ...

    def find_by_id(self, policy_id: str) -> Optional[any]:
        """Retrieve policy by ID"""
        ...

    def delete(self, policy_id: str) -> bool:
        """Delete policy by ID"""
        ...

    def find_compliance_rules(self, framework: str) -> List[ComplianceRuleDTO]:
        """Retrieve compliance rules for framework"""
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

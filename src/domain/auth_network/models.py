"""Auth/Network Security Domain Models - Core business logic encapsulated in entities"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional, List, cast
from enum import Enum


# ============================================================================
# ENUMERATIONS
# ============================================================================

class NetworkPolicyType(str, Enum):
    """Network policy type classification"""
    IP_WHITELIST = "IP_WHITELIST"
    VPC_RULES = "VPC_RULES"
    PERIMETER = "PERIMETER"


class AuthenticationMethod(str, Enum):
    """Authentication method types"""
    PASSWORD = "PASSWORD"
    MFA = "MFA"
    SSO = "SSO"
    OAUTH = "OAUTH"


class ComplianceFramework(str, Enum):
    """Supported compliance frameworks"""
    SOC2 = "SOC2"
    HIPAA = "HIPAA"
    PCI_DSS = "PCI_DSS"
    GDPR = "GDPR"
    INTERNAL = "INTERNAL"


# ============================================================================
# DOMAIN MODELS
# ============================================================================

@dataclass(frozen=True)
class IPWhitelistEntry:
    """
    IP whitelist entry for network security.

    Encapsulates:
    - IP address and CIDR notation
    - Geographic/department association
    - Approval and audit trails
    """
    entry_id: str
    ip_address: str
    cidr_notation: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    approved_by: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate IP entry business rules"""
        errors: List[str] = []
        if not self.entry_id:
            errors.append("IP entry ID is required")
        if not self.ip_address:
            errors.append("IP address is required")
        return errors


@dataclass(frozen=True)
class NetworkSecurityPolicy:
    """
    Network security policy definition.

    Encapsulates:
    - Policy metadata and type
    - Network perimeter rules
    - VPC and IP whitelist configurations
    """
    policy_id: str
    policy_name: str
    policy_type: str  # NetworkPolicyType value
    description: Optional[str] = None
    is_enabled: bool = True
    ip_whitelist_entries: List[str] = field(default_factory=lambda: cast(List[str], []))
    vpc_rules: List[str] = field(default_factory=lambda: cast(List[str], []))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate network policy business rules"""
        errors: List[str] = []
        if not self.policy_id:
            errors.append("Policy ID is required")
        if not self.policy_name:
            errors.append("Policy name is required")
        if self.policy_type not in [e.value for e in NetworkPolicyType]:
            errors.append(f"Invalid policy type: {self.policy_type}")
        return errors


@dataclass(frozen=True)
class AuthenticationPolicy:
    """
    Authentication policy configuration.

    Encapsulates:
    - Authentication requirements (MFA, SSO)
    - IP restrictions
    - Approval workflows
    """
    policy_id: str
    policy_name: str
    description: Optional[str] = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: List[str] = field(default_factory=lambda: cast(List[str], []))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None
    is_enabled: bool = True

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate authentication policy business rules"""
        errors: List[str] = []
        if not self.policy_id:
            errors.append("Policy ID is required")
        if not self.policy_name:
            errors.append("Policy name is required")
        if not self.allowed_auth_methods:
            errors.append("At least one authentication method must be specified")
        return errors


@dataclass(frozen=True)
class ComplianceRule:
    """
    Compliance rule definition.

    Encapsulates:
    - Framework and requirements
    - Validation criteria
    - Remediation steps
    """
    rule_id: str
    rule_name: str
    framework: str  # ComplianceFramework value
    description: Optional[str] = None
    validation_criteria: Optional[str] = None
    remediation_steps: Optional[str] = None
    severity: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    is_mandatory: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate compliance rule business rules"""
        errors: List[str] = []
        if not self.rule_id:
            errors.append("Rule ID is required")
        if not self.rule_name:
            errors.append("Rule name is required")
        if self.framework not in [e.value for e in ComplianceFramework]:
            errors.append(f"Invalid compliance framework: {self.framework}")
        if self.severity not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            errors.append(f"Invalid severity level: {self.severity}")
        return errors


@dataclass(frozen=True)
class ComplianceValidationResult:
    """
    Result of compliance validation.

    Encapsulates:
    - Validation status
    - Failed rules and remediation paths
    - Overall compliance score
    """
    validation_id: str
    is_compliant: bool
    compliance_score: float  # 0-100
    framework: str
    failed_rules: List[str] = field(default_factory=lambda: cast(List[str], []))
    passed_rules: List[str] = field(default_factory=lambda: cast(List[str], []))
    remediation_required: List[str] = field(default_factory=lambda: cast(List[str], []))
    validated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate compliance result"""
        errors: List[str] = []
        if not self.validation_id:
            errors.append("Validation ID is required")
        if not (0 <= self.compliance_score <= 100):
            errors.append("Compliance score must be between 0 and 100")
        return errors

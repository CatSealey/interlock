"""Auth/Network Security contracts - Interfaces and DTOs"""
# pylint: disable=too-many-instance-attributes
# These DTOs intentionally mirror wide Snowflake object schemas (policies,
# whitelist entries); splitting them would not improve cohesion.

from dataclasses import dataclass, field
from typing import Any, Protocol

# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass(frozen=True)
class NetworkPolicyDTO:
    """DTO for network security policy"""
    policy_id: str
    policy_name: str
    policy_type: str
    description: str | None = None
    is_enabled: bool = True
    ip_whitelist_entries: list[str] = field(default_factory=list)
    vpc_rules: list[str] = field(default_factory=list)
    created_by: str | None = None
    scope: str = "ACCOUNT"
    bound_entities: list[str] = field(default_factory=list)
    blocked_ip_list: list[str] = field(default_factory=list)
    expiration_date: str | None = None


@dataclass(frozen=True)
class AuthenticationPolicyDTO:
    """DTO for authentication policy"""
    policy_id: str
    policy_name: str
    description: str | None = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: list[str] = field(default_factory=list)
    created_by: str | None = None
    is_enabled: bool = True
    enforcement_mode: str = "STRICT"
    client_types_allowed: list[str] = field(default_factory=list)
    attached_user_count: int = 0


@dataclass(frozen=True)
class IdentityDTO:
    """DTO for an identity in the authentication roster"""
    user_name: str
    user_type: str
    auth_method: str
    sso_enforced: bool = False
    mfa_enrolled: bool = False
    has_admin_privileges: bool = False
    drift_flag: str | None = None


@dataclass(frozen=True)
class NetworkSubnetDTO:
    """DTO for a network subnet observed in the topology explorer"""
    subnet_cidr: str
    policy_associations: list[str] = field(default_factory=list)
    last_active_timestamp: str | None = None
    connection_count_30d: int = 0
    risk_score: str = "LOW"
    risk_reason: str | None = None


@dataclass(frozen=True)
class AuditEventDTO:
    """DTO for a unified audit/security telemetry event"""
    audit_event_id: str
    timestamp: str
    category: str
    event_name: str
    actor: str
    client_ip: str | None = None
    session_id: str | None = None
    severity: str = "INFO"
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ServicePrincipalDTO:
    """DTO for a non-human service principal / service account"""
    service_account_id: str
    owner_email: str | None = None
    auth_type: str = "KEY_PAIR"
    key_age_days: int = 0
    rotation_status: str = "CURRENT"
    has_secondary_key: bool = False


@dataclass(frozen=True)
class SessionDTO:
    """DTO for an active database session"""
    session_id: str
    user_name: str
    initial_ip: str | None = None
    current_ip: str | None = None
    session_age_hours: float = 0.0
    anomaly_flag: str | None = None


@dataclass(frozen=True)
class DriftEventDTO:
    """DTO for a detected governance drift event (compliance domain)"""
    event_id: str
    timestamp: str
    event_type: str
    severity: str
    affected_object: str
    compliance_framework_impact: list[str] = field(default_factory=list)
    remediation_ddl: str | None = None


@dataclass(frozen=True)
class EvidencePackDTO:
    """DTO for a generated compliance evidence pack"""
    evidence_pack_id: str
    framework: str
    generated_at: str
    generated_by: str | None = None
    included_controls: list[str] = field(default_factory=list)
    artifact_uri: str | None = None


@dataclass(frozen=True)
class ComplianceRuleDTO:
    """DTO for compliance rule"""
    rule_id: str
    rule_name: str
    framework: str
    description: str | None = None
    validation_criteria: str | None = None
    remediation_steps: str | None = None
    severity: str = "MEDIUM"
    is_mandatory: bool = True


@dataclass(frozen=True)
class ComplianceValidationDTO:
    """DTO for compliance validation result"""
    validation_id: str
    is_compliant: bool
    compliance_score: float
    framework: str
    failed_rules: list[str] = field(default_factory=list)
    passed_rules: list[str] = field(default_factory=list)
    remediation_required: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class IPWhitelistEntryDTO:
    """DTO for IP whitelist entry"""
    entry_id: str
    ip_address: str
    cidr_notation: str | None = None
    description: str | None = None
    department: str | None = None
    approved_by: str | None = None
    is_active: bool = True


# ============================================================================
# REPOSITORY PROTOCOLS (contracts)
# ============================================================================

class AuthNetworkSecurityRepository(Protocol):
    """
    Repository protocol for auth/network security policies.

    Contract for persistence operations.
    """

    def save(
        self, entity: NetworkPolicyDTO | AuthenticationPolicyDTO
    ) -> NetworkPolicyDTO | AuthenticationPolicyDTO:
        """Persist policy (network or authentication)"""
        ...

    def find_all(self) -> list[NetworkPolicyDTO | AuthenticationPolicyDTO]:
        """Retrieve all policies"""
        ...

    def find_by_id(
        self, entity_id: str
    ) -> NetworkPolicyDTO | AuthenticationPolicyDTO | None:
        """Retrieve policy by ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete policy by ID"""
        ...

    def find_compliance_rules(self, framework: str) -> list[ComplianceRuleDTO]:
        """Retrieve compliance rules for framework"""
        ...

    def find_all_network_policies(self) -> list[NetworkPolicyDTO]:
        """Retrieve all network policies"""
        ...

    def find_network_policy_by_id(self, policy_id: str) -> NetworkPolicyDTO | None:
        """Retrieve network policy by ID"""
        ...

    def find_all_authentication_policies(self) -> list[AuthenticationPolicyDTO]:
        """Retrieve all authentication policies"""
        ...

    def find_authentication_policy_by_id(self, policy_id: str) -> AuthenticationPolicyDTO | None:
        """Retrieve authentication policy by ID"""
        ...


class NetworkPolicyDiscoveryRepository(Protocol):
    """Narrower read-only contract for managed network-policy lookup.

    ``AuthNetworkSecurityRepository`` also satisfies this Protocol
    structurally, but ``ComplianceService`` only ever reads managed network
    policies to compare against the live provider state -- it never
    persists/mutates policies -- so depending on this smaller interface
    (Interface Segregation) keeps its test doubles minimal.
    """

    def find_all_network_policies(self) -> list[NetworkPolicyDTO]:
        """Retrieve all network policies"""
        ...


class IPWhitelistRepository(Protocol):
    """Repository protocol for IP whitelist entries"""

    def save(self, entity: IPWhitelistEntryDTO) -> IPWhitelistEntryDTO:
        """Persist IP whitelist entry"""
        ...

    def find_all(self) -> list[IPWhitelistEntryDTO]:
        """Retrieve all IP entries"""
        ...

    def find_by_id(self, entity_id: str) -> IPWhitelistEntryDTO | None:
        """Retrieve entry by ID"""
        ...

    def find_by_ip(self, ip_address: str) -> IPWhitelistEntryDTO | None:
        """Retrieve entry by IP address"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete entry by ID"""
        ...


class IdentityRepository(Protocol):
    """Repository protocol for the authentication identity roster"""

    def save(self, entity: IdentityDTO) -> IdentityDTO:
        """Persist identity"""
        ...

    def find_all(self) -> list[IdentityDTO]:
        """Retrieve all identities"""
        ...

    def find_by_id(self, entity_id: str) -> IdentityDTO | None:
        """Retrieve identity by user name"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete identity by user name"""
        ...


class NetworkExplorerRepository(Protocol):
    """Repository protocol for network subnet/topology snapshots"""

    def save(self, entity: NetworkSubnetDTO) -> NetworkSubnetDTO:
        """Persist subnet snapshot"""
        ...

    def find_all(self) -> list[NetworkSubnetDTO]:
        """Retrieve all subnet snapshots"""
        ...

    def find_by_id(self, entity_id: str) -> NetworkSubnetDTO | None:
        """Retrieve subnet snapshot by CIDR"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete subnet snapshot by CIDR"""
        ...


class AuditRepository(Protocol):
    """Repository protocol for audit events"""

    def save(self, entity: AuditEventDTO) -> AuditEventDTO:
        """Persist audit event"""
        ...

    def find_all(self) -> list[AuditEventDTO]:
        """Retrieve all audit events"""
        ...

    def find_by_id(self, entity_id: str) -> AuditEventDTO | None:
        """Retrieve audit event by ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete audit event by ID"""
        ...


class ServicePrincipalRepository(Protocol):
    """Repository protocol for service principals"""

    def save(self, entity: ServicePrincipalDTO) -> ServicePrincipalDTO:
        """Persist service principal"""
        ...

    def find_all(self) -> list[ServicePrincipalDTO]:
        """Retrieve all service principals"""
        ...

    def find_by_id(self, entity_id: str) -> ServicePrincipalDTO | None:
        """Retrieve service principal by account ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete service principal by account ID"""
        ...


class SessionRepository(Protocol):
    """Repository protocol for session snapshots"""

    def save(self, entity: SessionDTO) -> SessionDTO:
        """Persist session snapshot"""
        ...

    def find_all(self) -> list[SessionDTO]:
        """Retrieve all session snapshots"""
        ...

    def find_by_id(self, entity_id: str) -> SessionDTO | None:
        """Retrieve session snapshot by session ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete session snapshot by session ID"""
        ...


# ============================================================================
# VALIDATOR PROTOCOLS (contracts)
# ============================================================================

class AuthNetworkValidator(Protocol):
    """Validator protocol for auth/network security"""

    def validate_network_policy(self, policy: NetworkPolicyDTO) -> list[str]:
        """Validate network security policy business rules"""
        ...

    def validate_auth_policy(self, policy: AuthenticationPolicyDTO) -> list[str]:
        """Validate authentication policy business rules"""
        ...

    def validate_compliance_rule(self, rule: ComplianceRuleDTO) -> list[str]:
        """Validate compliance rule business rules"""
        ...

    def validate_policies_for_compliance(
        self, policies: list[NetworkPolicyDTO]
    ) -> list[str]:
        """Validate policies for compliance readiness"""
        ...

    def validate_admin_lockout_prevention(
        self, policy: AuthenticationPolicyDTO, admin_identities: list[IdentityDTO]
    ) -> list[str]:
        """Reject an admin auth policy change that would remove all enforced MFA"""
        ...

    def validate_admin_self_lockout(
        self, policy: NetworkPolicyDTO, caller_ip: str | None
    ) -> list[str]:
        """Reject a network policy save that would lock out the caller's own IP"""
        ...

    def score_cidr_risk(self, cidr: str) -> str:
        """Score a CIDR block's exposure risk by prefix breadth"""
        ...

    def validate_stale_ip_purge(
        self,
        cidr: str,
        connection_count_30d: int,
        *,
        is_nat_exception: bool = False,
        is_owner_tagged: bool = False,
    ) -> list[str]:
        """Guard against purging a legitimate infrequent NAT exception"""
        ...

    def validate_key_rotation_state(self, key_age_days: int) -> list[str]:
        """Validate a service principal key's age against rotation thresholds"""
        ...

    def determine_rotation_status(self, key_age_days: int) -> str:
        """Classify a key's rotation status"""
        ...

"""Service-layer contracts for Auth/Network Security use cases.

Use cases depend on these Protocols rather than the concrete
``src.domain.auth_network.*_service``/``services`` classes, per Dependency
Inversion: it lets tests substitute lightweight stubs/mocks without those
doubles having to subclass the real service (structural typing), mirroring
``AuthNetworkExecutionGateway`` in ``execution_contracts.py``.
"""

from typing import List, Optional, Protocol

from src.domain.core.contracts import Result
from src.domain.auth_network.contracts import (
    AuditEventDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    ComplianceValidationDTO,
    DriftEventDTO,
    EvidencePackDTO,
    IdentityDTO,
    NetworkPolicyDTO,
    NetworkSubnetDTO,
    ServicePrincipalDTO,
    SessionDTO,
)


class AuthNetworkSecurityServiceProtocol(Protocol):
    """Contract for authentication/network policy and compliance-rule use cases."""

    def get_network_policies(self) -> List[NetworkPolicyDTO]:
        """Return all network policies."""
        ...

    def get_network_policy(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Return a network policy by id."""
        ...

    def create_network_policy(self, policy_dto: NetworkPolicyDTO) -> Result[NetworkPolicyDTO]:
        """Create a network policy."""
        ...

    def delete_network_policy(self, policy_id: str) -> Result[bool]:
        """Delete a network policy."""
        ...

    def get_authentication_policies(self) -> List[AuthenticationPolicyDTO]:
        """Return all authentication policies."""
        ...

    def get_authentication_policy(self, policy_id: str) -> Optional[AuthenticationPolicyDTO]:
        """Return an authentication policy by id."""
        ...

    def create_authentication_policy(
        self, policy_dto: AuthenticationPolicyDTO
    ) -> Result[AuthenticationPolicyDTO]:
        """Create an authentication policy."""
        ...

    def delete_authentication_policy(self, policy_id: str) -> Result[bool]:
        """Delete an authentication policy."""
        ...

    def get_compliance_rules(self, framework: str) -> List[ComplianceRuleDTO]:
        """Return compliance rules for a framework."""
        ...

    def validate_compliance(
        self, framework: str, policies: List[str]
    ) -> Result[ComplianceValidationDTO]:
        """Validate policies against a compliance framework."""
        ...


class IdentityServiceProtocol(Protocol):
    """Contract for Identity drift use cases."""

    def list_identities(self) -> Result[List[IdentityDTO]]:
        """Return all tracked identities."""
        ...

    def remediate_identity_drift(self, user_name: str, action: str) -> Result[IdentityDTO]:
        """Remediate drift for one identity."""
        ...


class NetworkExplorerServiceProtocol(Protocol):
    """Contract for Network Explorer use cases."""

    def list_topology(self) -> Result[List[NetworkSubnetDTO]]:
        """Return the account's network topology."""
        ...

    def purge_stale_ip(
        self, cidr: str, *, is_nat_exception: bool = False, is_owner_tagged: bool = False
    ) -> Result[bool]:
        """Purge a stale IP allowlist entry."""
        ...


class AuditServiceProtocol(Protocol):
    """Contract for Audit use cases."""

    def list_events(self, hours: int = 24) -> Result[List[AuditEventDTO]]:
        """Return audit events for the given lookback window."""
        ...

    def export_to_siem(self, destination: str, events: List[AuditEventDTO]) -> Result[bool]:
        """Export audit events to an external SIEM destination."""
        ...


class ServicePrincipalServiceProtocol(Protocol):
    """Contract for Service Principal use cases."""

    def list_service_principals(self) -> Result[List[ServicePrincipalDTO]]:
        """Return all registered service principals."""
        ...

    def register(self, service_principal: ServicePrincipalDTO) -> Result[ServicePrincipalDTO]:
        """Register a new service principal."""
        ...

    def rotate_key_pair(
        self, account_id: str, public_key_pem: str
    ) -> Result[ServicePrincipalDTO]:
        """Rotate a service principal's key pair."""
        ...

    def clear_primary_key(self, account_id: str) -> Result[bool]:
        """Clear a service principal's primary key."""
        ...


class SessionSecurityServiceProtocol(Protocol):
    """Contract for Session Security use cases."""

    def list_sessions(self) -> Result[List[SessionDTO]]:
        """Return all active sessions."""
        ...

    def kill_session(self, session_id: str) -> Result[bool]:
        """Terminate a session."""
        ...


class ComplianceServiceProtocol(Protocol):
    """Contract for Compliance use cases."""

    def detect_drift(self) -> Result[List[DriftEventDTO]]:
        """Detect compliance drift events."""
        ...

    def generate_evidence_pack(
        self, framework: str, generated_by: str, events: List[AuditEventDTO]
    ) -> Result[EvidencePackDTO]:
        """Generate a compliance evidence pack."""
        ...

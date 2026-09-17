"""Auth/Network Security Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List
from src.domain.auth_network.contracts import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceValidationDTO,
    ComplianceRuleDTO,
    IdentityDTO,
    NetworkSubnetDTO,
    AuditEventDTO,
    ServicePrincipalDTO,
    SessionDTO,
    DriftEventDTO,
    EvidencePackDTO,
)
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.auth_network.identity_service import IdentityService
from src.domain.auth_network.network_explorer_service import NetworkExplorerService
from src.domain.auth_network.audit_service import AuditService
from src.domain.auth_network.service_principal_service import ServicePrincipalService
from src.domain.auth_network.session_security_service import SessionSecurityService
from src.domain.auth_network.compliance_service import ComplianceService
from src.domain.core.exceptions import AppError


# ============================================================================
# REQUEST/RESPONSE DTOs
# ============================================================================

@dataclass
class CreateNetworkPolicyRequest:
    """DTO for create network policy request"""
    policy_name: str
    policy_type: str
    description: Optional[str] = None
    ip_whitelist_entries: Optional[List[str]] = None
    vpc_rules: Optional[List[str]] = None
    created_by: Optional[str] = None


@dataclass
class CreateNetworkPolicyResponse:
    """DTO for create network policy response"""
    success: bool
    policy: Optional[NetworkPolicyDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class CreateAuthenticationPolicyRequest:
    """DTO for create authentication policy request"""
    policy_name: str
    description: Optional[str] = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: Optional[List[str]] = None
    created_by: Optional[str] = None


@dataclass
class CreateAuthenticationPolicyResponse:
    """DTO for create authentication policy response"""
    success: bool
    policy: Optional[AuthenticationPolicyDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class ValidateComplianceRequest:
    """DTO for compliance validation request"""
    framework: str
    policies: List[str]


@dataclass
class ValidateComplianceResponse:
    """DTO for compliance validation response"""
    success: bool
    validation: Optional[ComplianceValidationDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class GetComplianceRulesRequest:
    """DTO for get compliance rules request"""
    framework: str


@dataclass
class GetComplianceRulesResponse:
    """DTO for get compliance rules response"""
    success: bool
    rules: Optional[List[ComplianceRuleDTO]] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


# ============================================================================
# USE CASES
# ============================================================================

class CreateNetworkPolicyUseCase:
    """Use case for creating a network security policy"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: CreateNetworkPolicyRequest
    ) -> CreateNetworkPolicyResponse:
        """Execute network policy creation"""
        try:
            # Validate request
            if not request.policy_name:
                return CreateNetworkPolicyResponse(
                    success=False,
                    errors=["Policy name required"]
                )

            if not request.policy_type:
                return CreateNetworkPolicyResponse(
                    success=False,
                    errors=["Policy type required"]
                )

            # Create DTO
            policy_dto = NetworkPolicyDTO(
                policy_id=f"netpol_{request.policy_name.lower().replace(' ', '_')}",
                policy_name=request.policy_name,
                policy_type=request.policy_type,
                description=request.description,
                ip_whitelist_entries=request.ip_whitelist_entries or [],
                vpc_rules=request.vpc_rules or [],
                created_by=request.created_by,
            )

            # Execute business logic
            result = self.service.create_network_policy(policy_dto)

            if result.is_success():
                return CreateNetworkPolicyResponse(
                    success=True,
                    policy=result.value,
                )
            return CreateNetworkPolicyResponse(
                success=False,
                errors=result.errors,
            )

        except AppError as e:
            return CreateNetworkPolicyResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


class CreateAuthenticationPolicyUseCase:
    """Use case for creating an authentication policy"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: CreateAuthenticationPolicyRequest
    ) -> CreateAuthenticationPolicyResponse:
        """Execute authentication policy creation"""
        try:
            # Validate request
            if not request.policy_name:
                return CreateAuthenticationPolicyResponse(
                    success=False,
                    errors=["Policy name required"]
                )

            if not request.allowed_auth_methods:
                return CreateAuthenticationPolicyResponse(
                    success=False,
                    errors=["At least one authentication method required"]
                )

            # Create DTO
            policy_dto = AuthenticationPolicyDTO(
                policy_id=f"authpol_{request.policy_name.lower().replace(' ', '_')}",
                policy_name=request.policy_name,
                description=request.description,
                requires_mfa=request.requires_mfa,
                requires_sso=request.requires_sso,
                ip_restricted=request.ip_restricted,
                allowed_auth_methods=request.allowed_auth_methods,
                created_by=request.created_by,
            )

            # Execute business logic
            result = self.service.create_authentication_policy(policy_dto)

            if result.is_success():
                return CreateAuthenticationPolicyResponse(
                    success=True,
                    policy=result.value,
                )
            return CreateAuthenticationPolicyResponse(
                success=False,
                errors=result.errors,
            )

        except AppError as e:
            return CreateAuthenticationPolicyResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


class ValidateComplianceUseCase:
    """Use case for validating compliance against a framework"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: ValidateComplianceRequest
    ) -> ValidateComplianceResponse:
        """Execute compliance validation"""
        try:
            # Validate request
            if not request.framework:
                return ValidateComplianceResponse(
                    success=False,
                    errors=["Compliance framework required"]
                )

            if not request.policies:
                return ValidateComplianceResponse(
                    success=False,
                    errors=["At least one policy required for validation"]
                )

            # Execute business logic
            result = self.service.validate_compliance(request.framework, request.policies)

            if result.is_success():
                return ValidateComplianceResponse(
                    success=True,
                    validation=result.value,
                )
            return ValidateComplianceResponse(
                success=False,
                errors=result.errors,
            )

        except AppError as e:
            return ValidateComplianceResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


class GetComplianceRulesUseCase:
    """Use case for retrieving compliance rules for a framework"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: GetComplianceRulesRequest
    ) -> GetComplianceRulesResponse:
        """Execute compliance rules retrieval"""
        try:
            # Validate request
            if not request.framework:
                return GetComplianceRulesResponse(
                    success=False,
                    errors=["Compliance framework required"]
                )

            # Execute business logic
            rules = self.service.get_compliance_rules(request.framework)

            return GetComplianceRulesResponse(
                success=True,
                rules=rules,
            )

        except AppError as e:
            return GetComplianceRulesResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


# ============================================================================
# IDENTITY / AUTH ROSTER
# ============================================================================

@dataclass
class ListIdentitiesRequest:
    """DTO for list identities request"""


@dataclass
class ListIdentitiesResponse:
    """DTO for list identities response"""
    success: bool
    identities: Optional[List[IdentityDTO]] = None
    errors: Optional[List[str]] = None


class ListIdentitiesUseCase:
    """Use case for listing the authentication identity roster"""

    def __init__(self, service: IdentityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ListIdentitiesRequest) -> ListIdentitiesResponse:
        """Execute identity roster retrieval"""
        del request
        result = self.service.list_identities()
        if result.is_success():
            return ListIdentitiesResponse(success=True, identities=result.value)
        return ListIdentitiesResponse(success=False, errors=result.errors)


@dataclass
class RemediateIdentityDriftRequest:
    """DTO for remediate identity drift request"""
    user_name: str
    action: str


@dataclass
class RemediateIdentityDriftResponse:
    """DTO for remediate identity drift response"""
    success: bool
    identity: Optional[IdentityDTO] = None
    errors: Optional[List[str]] = None


class RemediateIdentityDriftUseCase:
    """Use case for remediating flagged identity drift"""

    def __init__(self, service: IdentityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: RemediateIdentityDriftRequest) -> RemediateIdentityDriftResponse:
        """Execute identity drift remediation"""
        if not request.user_name:
            return RemediateIdentityDriftResponse(success=False, errors=["User name required"])

        result = self.service.remediate_identity_drift(request.user_name, request.action)
        if result.is_success():
            return RemediateIdentityDriftResponse(success=True, identity=result.value)
        return RemediateIdentityDriftResponse(success=False, errors=result.errors)


# ============================================================================
# NETWORK EXPLORER
# ============================================================================

@dataclass
class ListNetworkTopologyRequest:
    """DTO for list network topology request"""


@dataclass
class ListNetworkTopologyResponse:
    """DTO for list network topology response"""
    success: bool
    subnets: Optional[List[NetworkSubnetDTO]] = None
    errors: Optional[List[str]] = None


class ListNetworkTopologyUseCase:
    """Use case for building the network topology / subnet grid"""

    def __init__(self, service: NetworkExplorerService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ListNetworkTopologyRequest) -> ListNetworkTopologyResponse:
        """Execute network topology retrieval"""
        del request
        result = self.service.list_topology()
        if result.is_success():
            return ListNetworkTopologyResponse(success=True, subnets=result.value)
        return ListNetworkTopologyResponse(success=False, errors=result.errors)


@dataclass
class PurgeStaleIPRequest:
    """DTO for purge stale IP request"""
    cidr: str
    is_nat_exception: bool = False
    is_owner_tagged: bool = False


@dataclass
class PurgeStaleIPResponse:
    """DTO for purge stale IP response"""
    success: bool
    errors: Optional[List[str]] = None


class PurgeStaleIPUseCase:
    """Use case for purging a stale allowlisted CIDR"""

    def __init__(self, service: NetworkExplorerService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: PurgeStaleIPRequest) -> PurgeStaleIPResponse:
        """Execute stale IP purge"""
        if not request.cidr:
            return PurgeStaleIPResponse(success=False, errors=["CIDR required"])

        result = self.service.purge_stale_ip(
            request.cidr,
            is_nat_exception=request.is_nat_exception,
            is_owner_tagged=request.is_owner_tagged,
        )
        if result.is_success():
            return PurgeStaleIPResponse(success=True)
        return PurgeStaleIPResponse(success=False, errors=result.errors)


# ============================================================================
# AUDIT
# ============================================================================

@dataclass
class ListAuditEventsRequest:
    """DTO for list audit events request"""
    hours: int = 24


@dataclass
class ListAuditEventsResponse:
    """DTO for list audit events response"""
    success: bool
    events: Optional[List[AuditEventDTO]] = None
    errors: Optional[List[str]] = None


class ListAuditEventsUseCase:
    """Use case for listing unified audit/security telemetry events"""

    def __init__(self, service: AuditService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ListAuditEventsRequest) -> ListAuditEventsResponse:
        """Execute audit event retrieval"""
        result = self.service.list_events(hours=request.hours)
        if result.is_success():
            return ListAuditEventsResponse(success=True, events=result.value)
        return ListAuditEventsResponse(success=False, errors=result.errors)


@dataclass
class ExportAuditToSiemRequest:
    """DTO for export audit to SIEM request"""
    destination: str
    hours: int = 24


@dataclass
class ExportAuditToSiemResponse:
    """DTO for export audit to SIEM response"""
    success: bool
    exported_count: int = 0
    errors: Optional[List[str]] = None


class ExportAuditToSiemUseCase:
    """Use case for exporting audit events to a configured SIEM destination"""

    def __init__(self, audit_service: AuditService) -> None:
        """Initialize the component."""
        self.audit_service = audit_service

    def execute(self, request: ExportAuditToSiemRequest) -> ExportAuditToSiemResponse:
        """Execute audit export to SIEM"""
        if not request.destination:
            return ExportAuditToSiemResponse(success=False, errors=["SIEM destination required"])

        events_result = self.audit_service.list_events(hours=request.hours)
        if not events_result.is_success() or events_result.value is None:
            return ExportAuditToSiemResponse(success=False, errors=events_result.errors)

        export_result = self.audit_service.export_to_siem(request.destination, events_result.value)
        if export_result.is_success():
            return ExportAuditToSiemResponse(
                success=True, exported_count=len(events_result.value)
            )
        return ExportAuditToSiemResponse(success=False, errors=export_result.errors)


# ============================================================================
# SERVICE PRINCIPAL
# ============================================================================

@dataclass
class ListServicePrincipalsRequest:
    """DTO for list service principals request"""


@dataclass
class ListServicePrincipalsResponse:
    """DTO for list service principals response"""
    success: bool
    service_principals: Optional[List[ServicePrincipalDTO]] = None
    errors: Optional[List[str]] = None


class ListServicePrincipalsUseCase:
    """Use case for listing the service principal registry"""

    def __init__(self, service: ServicePrincipalService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: ListServicePrincipalsRequest
    ) -> ListServicePrincipalsResponse:
        """Execute service principal retrieval"""
        del request
        result = self.service.list_service_principals()
        if result.is_success():
            return ListServicePrincipalsResponse(success=True, service_principals=result.value)
        return ListServicePrincipalsResponse(success=False, errors=result.errors)


@dataclass
class RegisterServicePrincipalRequest:
    """DTO for register service principal request"""
    service_account_id: str
    owner_email: str
    auth_type: str = "KEY_PAIR"


@dataclass
class RegisterServicePrincipalResponse:
    """DTO for register service principal response"""
    success: bool
    service_principal: Optional[ServicePrincipalDTO] = None
    errors: Optional[List[str]] = None


class RegisterServicePrincipalUseCase:
    """Use case for registering a service principal's owner metadata"""

    def __init__(self, service: ServicePrincipalService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: RegisterServicePrincipalRequest
    ) -> RegisterServicePrincipalResponse:
        """Execute service principal registration"""
        if not request.service_account_id:
            return RegisterServicePrincipalResponse(
                success=False, errors=["Service account ID required"]
            )

        dto = ServicePrincipalDTO(
            service_account_id=request.service_account_id,
            owner_email=request.owner_email,
            auth_type=request.auth_type,
        )
        result = self.service.register(dto)
        if result.is_success():
            return RegisterServicePrincipalResponse(success=True, service_principal=result.value)
        return RegisterServicePrincipalResponse(success=False, errors=result.errors)


@dataclass
class RotateKeyPairRequest:
    """DTO for rotate key pair request"""
    service_account_id: str
    public_key_pem: str


@dataclass
class RotateKeyPairResponse:
    """DTO for rotate key pair response"""
    success: bool
    service_principal: Optional[ServicePrincipalDTO] = None
    errors: Optional[List[str]] = None


class RotateKeyPairUseCase:
    """Use case for zero-downtime RSA key-pair rotation"""

    def __init__(self, service: ServicePrincipalService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: RotateKeyPairRequest) -> RotateKeyPairResponse:
        """Execute key-pair rotation"""
        if not request.service_account_id or not request.public_key_pem:
            return RotateKeyPairResponse(
                success=False, errors=["Service account ID and public key required"]
            )

        result = self.service.rotate_key_pair(request.service_account_id, request.public_key_pem)
        if result.is_success():
            return RotateKeyPairResponse(success=True, service_principal=result.value)
        return RotateKeyPairResponse(success=False, errors=result.errors)


# ============================================================================
# SESSION & TOKEN SECURITY
# ============================================================================

@dataclass
class ListSessionsRequest:
    """DTO for list sessions request"""


@dataclass
class ListSessionsResponse:
    """DTO for list sessions response"""
    success: bool
    sessions: Optional[List[SessionDTO]] = None
    errors: Optional[List[str]] = None


class ListSessionsUseCase:
    """Use case for listing active sessions"""

    def __init__(self, service: SessionSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ListSessionsRequest) -> ListSessionsResponse:
        """Execute session retrieval"""
        del request
        result = self.service.list_sessions()
        if result.is_success():
            return ListSessionsResponse(success=True, sessions=result.value)
        return ListSessionsResponse(success=False, errors=result.errors)


@dataclass
class KillSessionRequest:
    """DTO for kill session request"""
    session_id: str


@dataclass
class KillSessionResponse:
    """DTO for kill session response"""
    success: bool
    errors: Optional[List[str]] = None


class KillSessionUseCase:
    """Use case for terminating a live session"""

    def __init__(self, service: SessionSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: KillSessionRequest) -> KillSessionResponse:
        """Execute session termination"""
        if not request.session_id:
            return KillSessionResponse(success=False, errors=["Session ID required"])

        result = self.service.kill_session(request.session_id)
        if result.is_success():
            return KillSessionResponse(success=True)
        return KillSessionResponse(success=False, errors=result.errors)


# ============================================================================
# COMPLIANCE: DRIFT DETECTION & EVIDENCE PACKS
# ============================================================================

@dataclass
class DetectDriftRequest:
    """DTO for detect drift request"""


@dataclass
class DetectDriftResponse:
    """DTO for detect drift response"""
    success: bool
    drift_events: Optional[List[DriftEventDTO]] = None
    errors: Optional[List[str]] = None


class DetectDriftUseCase:
    """Use case for detecting governance drift against the managed baseline"""

    def __init__(self, service: ComplianceService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: DetectDriftRequest) -> DetectDriftResponse:
        """Execute drift detection"""
        del request
        result = self.service.detect_drift()
        if result.is_success():
            return DetectDriftResponse(success=True, drift_events=result.value)
        return DetectDriftResponse(success=False, errors=result.errors)


@dataclass
class GenerateEvidencePackRequest:
    """DTO for generate evidence pack request"""
    framework: str
    generated_by: Optional[str] = None
    hours: int = 24 * 30


@dataclass
class GenerateEvidencePackResponse:
    """DTO for generate evidence pack response"""
    success: bool
    evidence_pack: Optional[EvidencePackDTO] = None
    errors: Optional[List[str]] = None


class GenerateEvidencePackUseCase:
    """Use case for generating an auditor-ready compliance evidence pack"""

    def __init__(self, compliance_service: ComplianceService, audit_service: AuditService) -> None:
        """Initialize the component."""
        self.compliance_service = compliance_service
        self.audit_service = audit_service

    def execute(self, request: GenerateEvidencePackRequest) -> GenerateEvidencePackResponse:
        """Execute evidence pack generation"""
        if not request.framework:
            return GenerateEvidencePackResponse(success=False, errors=["Framework required"])

        events_result = self.audit_service.list_events(hours=request.hours)
        events = events_result.value or [] if events_result.is_success() else []

        result = self.compliance_service.generate_evidence_pack(
            request.framework, request.generated_by or "SYSTEM", events
        )
        if result.is_success():
            return GenerateEvidencePackResponse(success=True, evidence_pack=result.value)
        return GenerateEvidencePackResponse(success=False, errors=result.errors)

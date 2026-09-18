"""Request/response schemas for the User Management governance endpoints.

The response models mirror their domain DTOs field for field, so a DTO is
converted with `model_from_dto` and no hand-written mapping is needed (DRY).
"""

from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any, Dict, List, Optional, Sequence, Type, TypeVar

from pydantic import BaseModel

ModelT = TypeVar("ModelT", bound=BaseModel)


def model_from_dto(model: Type[ModelT], dto: Any) -> ModelT:
    """Build a response model from a domain DTO of the same shape."""
    if not is_dataclass(dto) or isinstance(dto, type):
        raise TypeError(f"Expected a dataclass instance, received {type(dto)!r}")
    return model(**asdict(dto))


def models_from_dtos(model: Type[ModelT], dtos: Sequence[Any]) -> List[ModelT]:
    """Build a list of response models from domain DTOs."""
    return [model_from_dto(model, dto) for dto in dtos]


# ============================================================================
# SHARED
# ============================================================================


class OperationResponse(BaseModel):
    """Response for a generic operation with success/failure status."""
    success: bool
    message: str
    error: Optional[str] = None


class DdlStatementResponse(BaseModel):
    """Response for a single DDL statement in a deployment plan."""
    statement: str
    purpose: str


class DdlPlanResponse(BaseModel):
    """Response for a deployment plan containing DDL statements."""
    statements: List[DdlStatementResponse] = []
    warnings: List[str] = []
    blockers: List[str] = []


class ExecutionOutcomeResponse(BaseModel):
    """Response for the outcome of executing a deployment plan."""
    executed: List[str] = []
    failed: List[str] = []
    errors: List[str] = []


# ============================================================================
# PROVISIONING
# ============================================================================


class ProvisioningArchetypeResponse(BaseModel):
    """Response for a provisioning archetype."""
    identity_type: str
    label: str
    description: str
    user_type: str
    auth_policy: str
    requires_sso: bool
    requires_mfa: bool
    requires_local_password: bool
    requires_key_pair: bool
    requires_owner_email: bool
    blocks_browser_login: bool
    default_secondary_roles: str
    requires_dual_approval: bool
    password_max_age_days: Optional[int] = None


class ScimAttributes(BaseModel):
    """SCIM attributes for a user."""
    department: Optional[str] = None
    region: Optional[str] = None
    cost_center: Optional[str] = None
    manager: Optional[str] = None
    external_id: Optional[str] = None


class ProvisioningRequestPayload(BaseModel):
    """A provisioning request submitted by the workbench."""
    user_name: str
    email: str
    identity_type: str
    request_id: Optional[str] = None
    login_name: Optional[str] = None
    display_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    default_warehouse: Optional[str] = None
    default_namespace: Optional[str] = None
    default_role: Optional[str] = None
    comment: Optional[str] = None
    application_owner: Optional[str] = None
    business_justification: Optional[str] = None
    rsa_public_key: Optional[str] = None
    provisioning_source: str = "MANUAL"
    scim_attributes: ScimAttributes = ScimAttributes()
    requested_by: Optional[str] = None


class ProvisioningRequestResponse(BaseModel):
    """A provisioning request submitted by the workbench."""
    request_id: str
    user_name: str
    email: str
    identity_type: str
    login_name: Optional[str] = None
    display_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    default_warehouse: Optional[str] = None
    default_namespace: Optional[str] = None
    default_role: Optional[str] = None
    comment: Optional[str] = None
    application_owner: Optional[str] = None
    business_justification: Optional[str] = None
    rsa_public_key: Optional[str] = None
    provisioning_source: str
    provisioning_status: str
    scim_attributes: ScimAttributes
    approvals: List[str] = []
    created_at: Optional[str] = None
    executed_at: Optional[str] = None
    requested_by: Optional[str] = None


class IdentityCollisionResponse(BaseModel):
    """Response for a detected identity collision during provisioning."""
    existing_user_name: str
    existing_email: Optional[str] = None
    match_reason: str
    suggested_alias: Optional[str] = None


class ApprovalPayload(BaseModel):
    """Payload for approving or rejecting a provisioning request."""
    approver: str


# ============================================================================
# ROLE & SOD ASSIGNMENT
# ============================================================================


class SoDConflictResponse(BaseModel):
    """Response for a detected segregation of duties conflict."""
    rule_id: str
    rule_name: str
    severity: str
    conflicting_role: str
    is_inherited: bool
    inheritance_path: List[str] = []
    risk_impact: Optional[str] = None


class SoDScreeningResponse(BaseModel):
    """Response for a segregation of duties screening of a proposed role assignment."""
    user_name: str
    proposed_role: str
    is_compliant: bool
    severity: Optional[str] = None
    conflicts: List[SoDConflictResponse] = []
    direct_roles: List[str] = []
    inherited_roles: List[str] = []
    circular_dependency: Optional[List[str]] = None
    alternative_roles: List[str] = []


class RoleAssignmentPayload(BaseModel):
    """Payload for requesting a role assignment to a user."""
    user_name: str
    role_name: str
    justification: Optional[str] = None
    expiration_days: Optional[int] = None
    expiration_date: Optional[str] = None
    override_exception_id: Optional[str] = None


class RoleAssignmentResponse(BaseModel):
    """Response for a role assignment to a user."""
    user_name: str
    role_name: str
    binding_id: str
    expiration_date: Optional[str] = None


class TimeBoundAssignmentResponse(BaseModel):
    """Response for a time-bound role assignment to a user."""
    user_name: str
    role_name: str
    expiration_date: str
    days_remaining: int
    binding_id: Optional[str] = None


class ExceptionRequestPayload(BaseModel):
    """Payload for requesting a segregation of duties exception."""
    user_name: str
    role_name: str
    justification: str
    requested_by: Optional[str] = None
    expiration_days: Optional[int] = None


class ExceptionApprovalPayload(BaseModel):
    """Payload for approving a segregation of duties exception."""
    approver: str
    approver_role: str


class ExceptionRejectionPayload(BaseModel):
    """Payload for rejecting a segregation of duties exception."""
    approver: str
    reason: str


class SoDExceptionResponse(BaseModel):
    """Response for a segregation of duties exception."""
    exception_id: str
    user_name: str
    role_name: str
    conflict_rule_id: str
    severity: str
    justification: str
    status: str
    expiration_date: Optional[str] = None
    created_at: Optional[str] = None
    requested_by: Optional[str] = None
    department_head_approver: Optional[str] = None
    department_head_approved_at: Optional[str] = None
    compliance_approver: Optional[str] = None
    compliance_approved_at: Optional[str] = None
    rejected_by: Optional[str] = None
    rejection_reason: Optional[str] = None
    executed_at: Optional[str] = None


class ExpiredRevocationResponse(BaseModel):
    """Response for a revocation of expired role assignments or SoD exceptions."""
    revoked: List[str] = []
    failed: List[str] = []


# ============================================================================
# OFFBOARDING
# ============================================================================


class OwnedObjectResponse(BaseModel):
    """Response for an object owned by a user being offboarded."""
    object_name: str
    object_type: str
    target_owner_role: Optional[str] = None
    reassignment_status: str


class OffboardingStepResponse(BaseModel):
    """Response for a single step in an offboarding case."""
    step_id: str
    label: str
    status: str
    executed_at: Optional[str] = None
    error: Optional[str] = None


class OffboardingCaseResponse(BaseModel):
    """Response for an offboarding case for a user."""
    case_id: str
    user_name: str
    stage: str
    reason: Optional[str] = None
    idp_deactivated_at: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    grace_period_expires_at: Optional[str] = None
    reassignment_target_role: Optional[str] = None
    is_shared_service_account: bool = False
    application_owner: Optional[str] = None
    steps: List[OffboardingStepResponse] = []
    owned_objects: List[OwnedObjectResponse] = []
    revoked_roles: List[str] = []
    aborted_sessions: List[str] = []


class OffboardingCertificateResponse(BaseModel):
    """Response for an offboarding certificate for a user."""
    case_id: str
    user_name: str
    stage: str
    generated_at: str
    reason: Optional[str] = None
    idp_deactivated_at: Optional[str] = None
    grace_period_expires_at: Optional[str] = None
    steps: List[OffboardingStepResponse] = []
    revoked_roles: List[str] = []
    reassigned_objects: List[OwnedObjectResponse] = []
    aborted_sessions: List[str] = []


class OpenCasePayload(BaseModel):
    """Payload for opening an offboarding case for a user."""
    user_name: str
    reason: Optional[str] = None
    idp_deactivated_at: Optional[str] = None
    reassignment_target_role: Optional[str] = None
    is_shared_service_account: bool = False
    application_owner: Optional[str] = None


class ReassignmentTargetPayload(BaseModel):
    """Payload for setting a reassignment target role for an offboarding case."""
    target_role: str


# ============================================================================
# CREDENTIALS
# ============================================================================


class CredentialPolicyResponse(BaseModel):
    """Response for credential rotation policies."""
    key_pair_max_age_days: int
    pat_max_days_employee: int
    pat_max_days_contractor: int
    password_max_age_days: int
    warn_within_days: int


class CredentialRosterEntryResponse(BaseModel):
    """Response for a single entry in the credential roster."""
    identifier: str
    user_name: str
    user_type: str
    credential_type: str
    age_days: Optional[int] = None
    lifespan_days: Optional[int] = None
    rotation_status: str
    risk_severity: str
    fingerprint: Optional[str] = None
    expires_at: Optional[str] = None
    days_until_expiry: Optional[int] = None
    has_mfa: bool = False
    has_secondary_key_staged: bool = False
    owner_email: Optional[str] = None


class CredentialHealthResponse(BaseModel):
    """Response for the overall credential health of the environment."""
    active_key_pairs: int
    overdue_key_rotations: int
    active_pats: int
    expiring_pats: int
    password_users: int
    password_users_without_mfa: int
    rotation_compliance_rate: float


class KeyRotationResponse(BaseModel):
    """Response for a single key rotation event."""
    rotation_id: str
    user_name: str
    stage: str
    primary_fingerprint: Optional[str] = None
    secondary_fingerprint: Optional[str] = None
    staged_at: Optional[str] = None
    verified_at: Optional[str] = None
    completed_at: Optional[str] = None
    initiated_by: Optional[str] = None
    client_application: Optional[str] = None
    notes: Optional[str] = None


class StageKeyPayload(BaseModel):
    """Payload for staging a new key pair for a user."""
    public_key: str
    client_application: Optional[str] = None
    initiated_by: Optional[str] = None


class EnforcementResponse(BaseModel):
    """Response for enforcement of credential policies."""
    count: int = 0
    flagged_users: List[str] = []
    revoked: List[str] = []
    errors: List[str] = []


# ============================================================================
# PARTNERS
# ============================================================================


class PartnerResponse(BaseModel):
    """Response for a partner user."""
    partner_id: str
    partner_name: str
    user_name: str
    partner_type: str
    connection_status: str
    expiration_date: Optional[str] = None
    is_active: bool = True
    details: Optional[Dict[str, Any]] = None


class PartnerSummaryResponse(BaseModel):
    """Response for a summary of partner users."""
    active_partner_users: int
    expiring_within_14_days: int
    unassigned_sponsor: int
    missing_ip_policy: int
    attestation_overdue: int
    masking_gaps: int


class RegisterPartnerPayload(BaseModel):
    """Payload for registering a new partner user."""
    user_name: str
    vendor_organization: str
    internal_sponsor_email: str
    contract_expiration_date: str
    assigned_role: Optional[str] = None
    allowed_cidr_blocks: List[str] = []
    network_policy_name: Optional[str] = None
    contract_reference: Optional[str] = None
    data_masking_enforced: bool = False


class IsolationPayload(BaseModel):
    """Payload for isolating a partner user."""
    allowed_cidr_blocks: List[str] = []


class ExtendAccessPayload(BaseModel):
    """Payload for extending a partner user's access."""
    days: int = 30


class AttestationPayload(BaseModel):
    """Payload for attesting a partner user's access."""
    attested_by: str


class ReassignSponsorPayload(BaseModel):
    """Payload for reassigning a partner user's internal sponsor."""
    new_sponsor_email: str


class MaskingVerificationResponse(BaseModel):
    """Response for verifying a partner user's data masking enforcement."""
    partner_id: str
    assigned_role: Optional[str] = None
    data_masking_enforced: bool
    masked_roles: List[str] = []


class ExpirationAuditResponse(BaseModel):
    """Response for auditing partner user access expirations."""
    torn_down: List[str] = []
    warnings: List[str] = []
    errors: List[str] = []


# ============================================================================
# SERVICE ACCOUNTS
# ============================================================================


class ServiceAccountResponse(BaseModel):
    """Response for a service account."""
    account_name: str
    user_type: str
    auth_mode: str
    integration_tool: Optional[str] = None
    application_owner: Optional[str] = None
    business_unit: Optional[str] = None
    batch_cadence: str
    interactive_login_blocked: bool
    last_interactive_login: Optional[str] = None
    monthly_credit_burn: float
    granted_roles: List[str] = []
    over_privileged_roles: List[str] = []
    risk: str
    findings: List[str] = []
    is_registered: bool
    is_enabled: bool


class ServiceAccountSummaryResponse(BaseModel):
    """Response for a summary of service accounts."""
    service_principals: int
    key_pair_authenticated: int
    interactive_logins_detected: int
    unregistered_owners: int
    over_privileged: int
    total_monthly_credits: float


class ServiceAccountRegistrationPayload(BaseModel):
    """Payload for registering a new service account."""
    account_name: str
    integration_tool: Optional[str] = None
    application_owner: Optional[str] = None
    business_unit: Optional[str] = None
    batch_cadence: str = "CONTINUOUS"
    cost_center: Optional[str] = None
    notes: Optional[str] = None
    registered_by: Optional[str] = None


class ServiceAccountRegistrationResponse(BaseModel):
    """Response for a registered service account."""
    account_name: str
    integration_tool: Optional[str] = None
    application_owner: Optional[str] = None
    business_unit: Optional[str] = None
    batch_cadence: str
    cost_center: Optional[str] = None
    notes: Optional[str] = None
    registered_at: Optional[str] = None
    registered_by: Optional[str] = None


class ReassignOwnerPayload(BaseModel):
    """Payload for reassigning a service account's application owner."""
    application_owner: str
    business_unit: Optional[str] = None


class RemediationPayload(BaseModel):
    """Payload for remediating a service account's over-privileged roles."""
    public_key: Optional[str] = None

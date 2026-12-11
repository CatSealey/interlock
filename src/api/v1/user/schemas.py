"""Request/response schemas for the User Management governance endpoints.

The response models mirror their domain DTOs field for field, so a DTO is
converted with `model_from_dto` and no hand-written mapping is needed (DRY).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, is_dataclass
from typing import Any, TypeVar

from pydantic import BaseModel

ModelT = TypeVar("ModelT", bound=BaseModel)


def model_from_dto(model: type[ModelT], dto: Any) -> ModelT:
    """Build a response model from a domain DTO of the same shape."""
    if not is_dataclass(dto) or isinstance(dto, type):
        raise TypeError(f"Expected a dataclass instance, received {type(dto)!r}")
    return model(**asdict(dto))


def models_from_dtos(model: type[ModelT], dtos: Sequence[Any]) -> list[ModelT]:
    """Build a list of response models from domain DTOs."""
    return [model_from_dto(model, dto) for dto in dtos]


# ============================================================================
# SHARED
# ============================================================================


class OperationResponse(BaseModel):
    """Response for a generic operation with success/failure status."""
    success: bool
    message: str
    error: str | None = None


class DdlStatementResponse(BaseModel):
    """Response for a single DDL statement in a deployment plan."""
    statement: str
    purpose: str


class DdlPlanResponse(BaseModel):
    """Response for a deployment plan containing DDL statements."""
    statements: list[DdlStatementResponse] = []
    warnings: list[str] = []
    blockers: list[str] = []


class ExecutionOutcomeResponse(BaseModel):
    """Response for the outcome of executing a deployment plan."""
    executed: list[str] = []
    failed: list[str] = []
    errors: list[str] = []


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
    password_max_age_days: int | None = None


class ScimAttributes(BaseModel):
    """SCIM attributes for a user."""
    department: str | None = None
    region: str | None = None
    cost_center: str | None = None
    manager: str | None = None
    external_id: str | None = None


class ProvisioningRequestPayload(BaseModel):
    """A provisioning request submitted by the workbench."""
    user_name: str
    email: str
    identity_type: str
    request_id: str | None = None
    login_name: str | None = None
    display_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    default_warehouse: str | None = None
    default_namespace: str | None = None
    default_role: str | None = None
    comment: str | None = None
    application_owner: str | None = None
    business_justification: str | None = None
    rsa_public_key: str | None = None
    provisioning_source: str = "MANUAL"
    scim_attributes: ScimAttributes = ScimAttributes()
    requested_by: str | None = None


class ProvisioningRequestResponse(BaseModel):
    """A provisioning request submitted by the workbench."""
    request_id: str
    user_name: str
    email: str
    identity_type: str
    login_name: str | None = None
    display_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    default_warehouse: str | None = None
    default_namespace: str | None = None
    default_role: str | None = None
    comment: str | None = None
    application_owner: str | None = None
    business_justification: str | None = None
    rsa_public_key: str | None = None
    provisioning_source: str
    provisioning_status: str
    scim_attributes: ScimAttributes
    approvals: list[str] = []
    created_at: str | None = None
    executed_at: str | None = None
    requested_by: str | None = None


class IdentityCollisionResponse(BaseModel):
    """Response for a detected identity collision during provisioning."""
    existing_user_name: str
    existing_email: str | None = None
    match_reason: str
    suggested_alias: str | None = None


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
    inheritance_path: list[str] = []
    risk_impact: str | None = None


class SoDScreeningResponse(BaseModel):
    """Response for a segregation of duties screening of a proposed role assignment."""
    user_name: str
    proposed_role: str
    is_compliant: bool
    severity: str | None = None
    conflicts: list[SoDConflictResponse] = []
    direct_roles: list[str] = []
    inherited_roles: list[str] = []
    circular_dependency: list[str] | None = None
    alternative_roles: list[str] = []


class RoleAssignmentPayload(BaseModel):
    """Payload for requesting a role assignment to a user."""
    user_name: str
    role_name: str
    justification: str | None = None
    expiration_days: int | None = None
    expiration_date: str | None = None
    override_exception_id: str | None = None


class RoleAssignmentResponse(BaseModel):
    """Response for a role assignment to a user."""
    user_name: str
    role_name: str
    binding_id: str
    expiration_date: str | None = None


class TimeBoundAssignmentResponse(BaseModel):
    """Response for a time-bound role assignment to a user."""
    user_name: str
    role_name: str
    expiration_date: str
    days_remaining: int
    binding_id: str | None = None


class ExceptionRequestPayload(BaseModel):
    """Payload for requesting a segregation of duties exception."""
    user_name: str
    role_name: str
    justification: str
    requested_by: str | None = None
    expiration_days: int | None = None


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
    expiration_date: str | None = None
    created_at: str | None = None
    requested_by: str | None = None
    department_head_approver: str | None = None
    department_head_approved_at: str | None = None
    compliance_approver: str | None = None
    compliance_approved_at: str | None = None
    rejected_by: str | None = None
    rejection_reason: str | None = None
    executed_at: str | None = None


class ExpiredRevocationResponse(BaseModel):
    """Response for a revocation of expired role assignments or SoD exceptions."""
    revoked: list[str] = []
    failed: list[str] = []


# ============================================================================
# OFFBOARDING
# ============================================================================


class OwnedObjectResponse(BaseModel):
    """Response for an object owned by a user being offboarded."""
    object_name: str
    object_type: str
    target_owner_role: str | None = None
    reassignment_status: str


class OffboardingStepResponse(BaseModel):
    """Response for a single step in an offboarding case."""
    step_id: str
    label: str
    status: str
    executed_at: str | None = None
    error: str | None = None


class OffboardingCaseResponse(BaseModel):
    """Response for an offboarding case for a user."""
    case_id: str
    user_name: str
    stage: str
    reason: str | None = None
    idp_deactivated_at: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    grace_period_expires_at: str | None = None
    reassignment_target_role: str | None = None
    is_shared_service_account: bool = False
    application_owner: str | None = None
    steps: list[OffboardingStepResponse] = []
    owned_objects: list[OwnedObjectResponse] = []
    revoked_roles: list[str] = []
    aborted_sessions: list[str] = []


class OffboardingCertificateResponse(BaseModel):
    """Response for an offboarding certificate for a user."""
    case_id: str
    user_name: str
    stage: str
    generated_at: str
    reason: str | None = None
    idp_deactivated_at: str | None = None
    grace_period_expires_at: str | None = None
    steps: list[OffboardingStepResponse] = []
    revoked_roles: list[str] = []
    reassigned_objects: list[OwnedObjectResponse] = []
    aborted_sessions: list[str] = []


class OpenCasePayload(BaseModel):
    """Payload for opening an offboarding case for a user."""
    user_name: str
    reason: str | None = None
    idp_deactivated_at: str | None = None
    reassignment_target_role: str | None = None
    is_shared_service_account: bool = False
    application_owner: str | None = None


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
    age_days: int | None = None
    lifespan_days: int | None = None
    rotation_status: str
    risk_severity: str
    fingerprint: str | None = None
    expires_at: str | None = None
    days_until_expiry: int | None = None
    has_mfa: bool = False
    has_secondary_key_staged: bool = False
    owner_email: str | None = None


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
    primary_fingerprint: str | None = None
    secondary_fingerprint: str | None = None
    staged_at: str | None = None
    verified_at: str | None = None
    completed_at: str | None = None
    initiated_by: str | None = None
    client_application: str | None = None
    notes: str | None = None


class StageKeyPayload(BaseModel):
    """Payload for staging a new key pair for a user."""
    public_key: str
    client_application: str | None = None
    initiated_by: str | None = None


class EnforcementResponse(BaseModel):
    """Response for enforcement of credential policies."""
    count: int = 0
    flagged_users: list[str] = []
    revoked: list[str] = []
    errors: list[str] = []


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
    expiration_date: str | None = None
    is_active: bool = True
    details: dict[str, Any] | None = None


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
    assigned_role: str | None = None
    allowed_cidr_blocks: list[str] = []
    network_policy_name: str | None = None
    contract_reference: str | None = None
    data_masking_enforced: bool = False


class IsolationPayload(BaseModel):
    """Payload for isolating a partner user."""
    allowed_cidr_blocks: list[str] = []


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
    assigned_role: str | None = None
    data_masking_enforced: bool
    masked_roles: list[str] = []


class ExpirationAuditResponse(BaseModel):
    """Response for auditing partner user access expirations."""
    torn_down: list[str] = []
    warnings: list[str] = []
    errors: list[str] = []


# ============================================================================
# SERVICE ACCOUNTS
# ============================================================================


class ServiceAccountResponse(BaseModel):
    """Response for a service account."""
    account_name: str
    user_type: str
    auth_mode: str
    integration_tool: str | None = None
    application_owner: str | None = None
    business_unit: str | None = None
    batch_cadence: str
    interactive_login_blocked: bool
    last_interactive_login: str | None = None
    monthly_credit_burn: float
    granted_roles: list[str] = []
    over_privileged_roles: list[str] = []
    risk: str
    findings: list[str] = []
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
    integration_tool: str | None = None
    application_owner: str | None = None
    business_unit: str | None = None
    batch_cadence: str = "CONTINUOUS"
    cost_center: str | None = None
    notes: str | None = None
    registered_by: str | None = None


class ServiceAccountRegistrationResponse(BaseModel):
    """Response for a registered service account."""
    account_name: str
    integration_tool: str | None = None
    application_owner: str | None = None
    business_unit: str | None = None
    batch_cadence: str
    cost_center: str | None = None
    notes: str | None = None
    registered_at: str | None = None
    registered_by: str | None = None


class ReassignOwnerPayload(BaseModel):
    """Payload for reassigning a service account's application owner."""
    application_owner: str
    business_unit: str | None = None


class RemediationPayload(BaseModel):
    """Payload for remediating a service account's over-privileged roles."""
    public_key: str | None = None

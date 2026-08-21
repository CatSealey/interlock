"""Contracts for the user-management governance workflows.

Covers the six User Management tabs: provisioning, role & SoD assignment,
offboarding, credentials & tokens, partner access, and service accounts.

Every DTO here is provider-agnostic. Anything that needs provider-specific SQL
is expressed as a narrow gateway protocol so the domain depends on abstractions
only (DIP) and each consumer sees just the methods it uses (ISP).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Mapping, Optional, Protocol, Sequence

# ============================================================================
# SHARED VALUE OBJECTS
# ============================================================================


@dataclass(frozen=True)
class DdlStatementDTO:
    """A single rendered statement plus what it is meant to achieve."""
    statement: str
    purpose: str


@dataclass(frozen=True)
class DdlPlanDTO:
    """Dry-run output: the exact statements, plus anything the operator should know."""
    statements: List[DdlStatementDTO] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    blockers: List[str] = field(default_factory=list)

    @property
    def is_executable(self) -> bool:
        """Return whether is executable."""
        return not self.blockers and bool(self.statements)

    @property
    def script(self) -> str:
        """Execute the script operation."""
        return "\n".join(f"{s.statement};" for s in self.statements)


@dataclass(frozen=True)
class ExecutionOutcomeDTO:
    """Result of executing a plan against the target engine."""
    executed: List[str] = field(default_factory=list)
    failed: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def is_complete(self) -> bool:
        """Return whether is complete."""
        return not self.failed and not self.errors


# ============================================================================
# TAB 1 - PROVISIONING
# ============================================================================

IDENTITY_TYPE_HUMAN_SSO = "HUMAN_SSO"
IDENTITY_TYPE_SERVICE_PRINCIPAL = "SERVICE_PRINCIPAL"
IDENTITY_TYPE_BREAK_GLASS = "BREAK_GLASS_ADMIN"

PROVISIONING_STATUS_DRAFT = "DRAFT"
PROVISIONING_STATUS_STAGED = "STAGED_FOR_EXECUTION"
PROVISIONING_STATUS_APPROVED = "APPROVED"
PROVISIONING_STATUS_EXECUTED = "EXECUTED"
PROVISIONING_STATUS_FAILED = "FAILED"


@dataclass(frozen=True)
class ProvisioningArchetypeDTO:
    """A pre-configured identity template (Human SSO, Service Principal, Break-Glass)."""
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


@dataclass(frozen=True)
class ScimAttributesDTO:
    """IdP attributes synchronised into user tags to fuel ABAC / RLS policies."""
    department: Optional[str] = None
    region: Optional[str] = None
    cost_center: Optional[str] = None
    manager: Optional[str] = None
    external_id: Optional[str] = None

    def as_tag_map(self) -> Dict[str, str]:
        """Non-empty attributes as upper-case tag name -> value."""
        pairs = {
            "DEPARTMENT": self.department,
            "REGION": self.region,
            "COST_CENTER": self.cost_center,
            "MANAGER": self.manager,
            "IDP_EXTERNAL_ID": self.external_id,
        }
        return {name: value for name, value in pairs.items() if value}


@dataclass(frozen=True)
class ProvisioningRequestDTO:
    """A provisioning request, from draft through to executed."""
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
    provisioning_source: str = "MANUAL"
    provisioning_status: str = PROVISIONING_STATUS_DRAFT
    scim_attributes: ScimAttributesDTO = field(default_factory=ScimAttributesDTO)
    approvals: List[str] = field(default_factory=list)
    created_at: Optional[str] = None
    executed_at: Optional[str] = None
    requested_by: Optional[str] = None


@dataclass(frozen=True)
class IdentityCollisionDTO:
    """An existing identity that may be the same person under another name."""
    existing_user_name: str
    existing_email: Optional[str]
    match_reason: str
    suggested_alias: Optional[str] = None


# ============================================================================
# TAB 2 - ROLE & SOD ASSIGNMENT
# ============================================================================

SOD_SEVERITY_ORDER = ("LOW", "MEDIUM", "HIGH", "CRITICAL")

EXCEPTION_STATUS_PENDING = "PENDING_APPROVAL"
EXCEPTION_STATUS_PARTIAL = "PARTIALLY_APPROVED"
EXCEPTION_STATUS_APPROVED = "APPROVED"
EXCEPTION_STATUS_REJECTED = "REJECTED"
EXCEPTION_STATUS_EXECUTED = "EXECUTED"

APPROVER_ROLE_DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
APPROVER_ROLE_COMPLIANCE = "COMPLIANCE_OFFICER"


@dataclass(frozen=True)
class SoDConflictDTO:
    """One violated SoD rule, with the inheritance path that caused it."""
    rule_id: str
    rule_name: str
    severity: str
    conflicting_role: str
    is_inherited: bool
    inheritance_path: List[str] = field(default_factory=list)
    risk_impact: Optional[str] = None


@dataclass(frozen=True)
class SoDScreeningResultDTO:
    """Pre-assignment screening of a proposed grant."""
    user_name: str
    proposed_role: str
    is_compliant: bool
    severity: Optional[str] = None
    conflicts: List[SoDConflictDTO] = field(default_factory=list)
    direct_roles: List[str] = field(default_factory=list)
    inherited_roles: List[str] = field(default_factory=list)
    circular_dependency: Optional[List[str]] = None
    alternative_roles: List[str] = field(default_factory=list)

    @property
    def requires_exception(self) -> bool:
        """Return whether requires exception."""
        return bool(self.conflicts)


@dataclass(frozen=True)
class RoleAssignmentRequestDTO:
    """A proposed (optionally time-bound) role assignment."""
    user_name: str
    role_name: str
    justification: Optional[str] = None
    expiration_days: Optional[int] = None
    expiration_date: Optional[str] = None
    override_exception_id: Optional[str] = None


@dataclass(frozen=True)
class SoDExceptionRequestDTO:
    """A dual-approval break-glass exception for a conflicting grant."""
    exception_id: str
    user_name: str
    role_name: str
    conflict_rule_id: str
    severity: str
    justification: str
    status: str = EXCEPTION_STATUS_PENDING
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

    @property
    def is_fully_approved(self) -> bool:
        """Return whether is fully approved."""
        return bool(self.department_head_approver and self.compliance_approver)


@dataclass(frozen=True)
class TimeBoundAssignmentDTO:
    """An active assignment carrying an expiry, for the expiration monitor."""
    user_name: str
    role_name: str
    expiration_date: str
    days_remaining: int
    binding_id: Optional[str] = None


# ============================================================================
# TAB 3 - OFFBOARDING
# ============================================================================

OFFBOARDING_STAGE_PENDING = "PENDING"
OFFBOARDING_STAGE_SOFT_LOCKED = "SOFT_LOCKED"
OFFBOARDING_STAGE_REASSIGNED = "OWNERSHIP_REASSIGNED"
OFFBOARDING_STAGE_PURGED = "PURGED"

STEP_STATUS_PENDING = "PENDING"
STEP_STATUS_COMPLETED = "COMPLETED"
STEP_STATUS_FAILED = "FAILED"
STEP_STATUS_LOCKED = "LOCKED"

STEP_SOFT_LOCK = "SOFT_LOCK"
STEP_REVOKE_ROLES = "REVOKE_ROLES"
STEP_REASSIGN_OBJECTS = "REASSIGN_OBJECTS"
STEP_DROP_IDENTITY = "DROP_IDENTITY"

DEFAULT_GRACE_PERIOD_DAYS = 30


@dataclass(frozen=True)
class OwnedObjectDTO:
    """A database object owned by the offboarding target."""
    object_name: str
    object_type: str
    target_owner_role: Optional[str] = None
    reassignment_status: str = STEP_STATUS_PENDING


@dataclass(frozen=True)
class OffboardingStepDTO:
    """One step of the staged offboarding pipeline."""
    step_id: str
    label: str
    status: str = STEP_STATUS_PENDING
    executed_at: Optional[str] = None
    error: Optional[str] = None

    @property
    def is_complete(self) -> bool:
        """Return whether is complete."""
        return self.status == STEP_STATUS_COMPLETED


@dataclass(frozen=True)
class OffboardingCaseDTO:
    """The lifecycle record for one offboarded identity."""
    case_id: str
    user_name: str
    stage: str = OFFBOARDING_STAGE_PENDING
    reason: Optional[str] = None
    idp_deactivated_at: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    grace_period_expires_at: Optional[str] = None
    reassignment_target_role: Optional[str] = None
    is_shared_service_account: bool = False
    application_owner: Optional[str] = None
    steps: List[OffboardingStepDTO] = field(default_factory=list)
    owned_objects: List[OwnedObjectDTO] = field(default_factory=list)
    revoked_roles: List[str] = field(default_factory=list)
    aborted_sessions: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class OffboardingCertificateDTO:
    """Auditor-ready evidence of a completed offboarding."""
    case_id: str
    user_name: str
    stage: str
    generated_at: str
    reason: Optional[str]
    idp_deactivated_at: Optional[str]
    grace_period_expires_at: Optional[str]
    steps: List[OffboardingStepDTO] = field(default_factory=list)
    revoked_roles: List[str] = field(default_factory=list)
    reassigned_objects: List[OwnedObjectDTO] = field(default_factory=list)
    aborted_sessions: List[str] = field(default_factory=list)


# ============================================================================
# TAB 4 - CREDENTIALS & TOKENS
# ============================================================================

CREDENTIAL_TYPE_KEY_PAIR = "RSA_KEY_PAIR"
CREDENTIAL_TYPE_PAT = "PAT_TOKEN"
CREDENTIAL_TYPE_PASSWORD = "LOCAL_PASSWORD"

ROTATION_STATUS_CURRENT = "CURRENT"
ROTATION_STATUS_DUE_SOON = "DUE_SOON"
ROTATION_STATUS_OVERDUE = "OVERDUE"
ROTATION_STATUS_NO_MFA = "NO_MFA"

ROTATION_STAGE_NOT_STARTED = "NOT_STARTED"
ROTATION_STAGE_STAGED = "SECONDARY_STAGED"
ROTATION_STAGE_VERIFIED = "SECONDARY_VERIFIED"
ROTATION_STAGE_COMPLETED = "COMPLETED"

RISK_LOW = "LOW"
RISK_MEDIUM = "MEDIUM"
RISK_HIGH = "HIGH"
RISK_CRITICAL = "CRITICAL"


@dataclass(frozen=True)
class CredentialPolicyDTO:
    """Corporate ceilings applied to credential lifetimes."""
    key_pair_max_age_days: int = 90
    pat_max_days_employee: int = 90
    pat_max_days_contractor: int = 30
    password_max_age_days: int = 90
    warn_within_days: int = 14


@dataclass(frozen=True)
class CredentialRosterEntryDTO:
    """One row of the credential & token roster."""
    identifier: str
    user_name: str
    user_type: str
    credential_type: str
    age_days: Optional[int]
    lifespan_days: Optional[int]
    rotation_status: str
    risk_severity: str
    fingerprint: Optional[str] = None
    expires_at: Optional[str] = None
    days_until_expiry: Optional[int] = None
    has_mfa: bool = False
    has_secondary_key_staged: bool = False
    owner_email: Optional[str] = None


@dataclass(frozen=True)
class CredentialHealthSummaryDTO:
    """Header metrics for the Credentials & Tokens tab."""
    active_key_pairs: int = 0
    overdue_key_rotations: int = 0
    active_pats: int = 0
    expiring_pats: int = 0
    password_users: int = 0
    password_users_without_mfa: int = 0
    rotation_compliance_rate: float = 100.0


@dataclass(frozen=True)
class KeyRotationDTO:
    """State of a zero-downtime dual key-pair rotation."""
    rotation_id: str
    user_name: str
    stage: str = ROTATION_STAGE_NOT_STARTED
    primary_fingerprint: Optional[str] = None
    secondary_fingerprint: Optional[str] = None
    staged_at: Optional[str] = None
    verified_at: Optional[str] = None
    completed_at: Optional[str] = None
    initiated_by: Optional[str] = None
    client_application: Optional[str] = None
    notes: Optional[str] = None


# ============================================================================
# TAB 5 - PARTNER ACCESS
# ============================================================================

PARTNER_STATUS_ACTIVE = "ACTIVE"
PARTNER_STATUS_EXPIRING = "EXPIRING"
PARTNER_STATUS_EXPIRED = "EXPIRED"
PARTNER_STATUS_REVOKED = "REVOKED"

ATTESTATION_INTERVAL_DAYS = 30


@dataclass(frozen=True)
class PartnerSummaryDTO:
    """Header metrics for the Partner Access tab."""
    active_partner_users: int = 0
    expiring_within_14_days: int = 0
    unassigned_sponsor: int = 0
    missing_ip_policy: int = 0
    attestation_overdue: int = 0
    masking_gaps: int = 0


@dataclass(frozen=True)
class PartnerAttestationDTO:
    """A sponsor's confirmation that a partner still needs access."""
    attested_at: str
    attested_by: str
    next_due_at: str


# ============================================================================
# TAB 6 - SERVICE ACCOUNTS / NON-HUMAN IDENTITIES
# ============================================================================

AUTH_MODE_KEY_PAIR = "RSA_KEY_PAIR"
AUTH_MODE_PAT = "PAT_TOKEN"
AUTH_MODE_PASSWORD = "PASSWORD"
AUTH_MODE_OAUTH = "OAUTH"

BATCH_CADENCE_CONTINUOUS = "CONTINUOUS"
BATCH_CADENCE_DAILY = "DAILY"
BATCH_CADENCE_QUARTERLY = "QUARTERLY"
BATCH_CADENCE_ANNUAL = "ANNUAL"

INACTIVITY_SAFEGUARD_CADENCES = (BATCH_CADENCE_QUARTERLY, BATCH_CADENCE_ANNUAL)


@dataclass(frozen=True)
class ServiceAccountRegistrationDTO:
    """Governance metadata registered against a non-human identity."""
    account_name: str
    integration_tool: Optional[str] = None
    application_owner: Optional[str] = None
    business_unit: Optional[str] = None
    batch_cadence: str = BATCH_CADENCE_CONTINUOUS
    cost_center: Optional[str] = None
    notes: Optional[str] = None
    registered_at: Optional[str] = None
    registered_by: Optional[str] = None


@dataclass(frozen=True)
class ServiceAccountDTO:
    """A non-human identity merged from the catalog and the registry."""
    account_name: str
    user_type: str
    auth_mode: str
    integration_tool: Optional[str] = None
    application_owner: Optional[str] = None
    business_unit: Optional[str] = None
    batch_cadence: str = BATCH_CADENCE_CONTINUOUS
    interactive_login_blocked: bool = False
    last_interactive_login: Optional[str] = None
    monthly_credit_burn: float = 0.0
    granted_roles: List[str] = field(default_factory=list)
    over_privileged_roles: List[str] = field(default_factory=list)
    risk: str = RISK_LOW
    findings: List[str] = field(default_factory=list)
    is_registered: bool = False
    is_enabled: bool = True


@dataclass(frozen=True)
class ServiceAccountSummaryDTO:
    """Header metrics for the Service Accounts tab."""
    service_principals: int = 0
    key_pair_authenticated: int = 0
    interactive_logins_detected: int = 0
    unregistered_owners: int = 0
    over_privileged: int = 0
    total_monthly_credits: float = 0.0


# ============================================================================
# NATIVE CATALOG FACTS (returned by gateways)
# ============================================================================


@dataclass(frozen=True)
class NativeCredentialFactsDTO:
    """What the engine knows about one identity's credentials."""
    user_name: str
    user_type: str
    has_password: bool = False
    has_mfa: bool = False
    has_pat: bool = False
    has_rsa_public_key: bool = False
    has_rsa_public_key_2: bool = False
    rsa_public_key_fingerprint: Optional[str] = None
    rsa_public_key_2_fingerprint: Optional[str] = None
    rsa_public_key_last_set_at: Optional[str] = None
    rsa_public_key_2_last_set_at: Optional[str] = None
    password_last_set_at: Optional[str] = None
    days_to_expiry: Optional[int] = None
    owner_email: Optional[str] = None


@dataclass(frozen=True)
class ActiveSessionDTO:
    """An open session for an identity."""
    session_id: str
    user_name: str
    started_at: Optional[str] = None
    client_application: Optional[str] = None


@dataclass(frozen=True)
class InteractiveLoginDTO:
    """A browser/console login by an identity."""
    user_name: str
    last_login_at: str
    client_application: str


# ============================================================================
# REPOSITORY PROTOCOLS
# ============================================================================


class ProvisioningRequestRepository(Protocol):
    """Persistence for provisioning requests."""

    def save(self, entity: ProvisioningRequestDTO) -> ProvisioningRequestDTO:
        """Execute the save operation."""
        raise NotImplementedError
    def find_all(self) -> List[ProvisioningRequestDTO]:
        """Execute the find all operation."""
        raise NotImplementedError
    def find_by_id(self, entity_id: str) -> Optional[ProvisioningRequestDTO]:
        """Execute the find by id operation."""
        raise NotImplementedError
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        raise NotImplementedError


class SoDExceptionRequestRepository(Protocol):
    """Persistence for SoD exception requests."""

    def save(self, entity: SoDExceptionRequestDTO) -> SoDExceptionRequestDTO:
        """Execute the save operation."""
        raise NotImplementedError
    def find_all(self) -> List[SoDExceptionRequestDTO]:
        """Execute the find all operation."""
        raise NotImplementedError
    def find_by_id(self, entity_id: str) -> Optional[SoDExceptionRequestDTO]:
        """Execute the find by id operation."""
        raise NotImplementedError
    def find_by_user(self, user_name: str) -> List[SoDExceptionRequestDTO]:
        """Execute the find by user operation."""
        raise NotImplementedError
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        raise NotImplementedError


class OffboardingCaseRepository(Protocol):
    """Persistence for offboarding lifecycle cases."""

    def save(self, entity: OffboardingCaseDTO) -> OffboardingCaseDTO:
        """Execute the save operation."""
        raise NotImplementedError
    def find_all(self) -> List[OffboardingCaseDTO]:
        """Execute the find all operation."""
        raise NotImplementedError
    def find_by_id(self, entity_id: str) -> Optional[OffboardingCaseDTO]:
        """Execute the find by id operation."""
        raise NotImplementedError
    def find_by_user(self, user_name: str) -> Optional[OffboardingCaseDTO]:
        """Execute the find by user operation."""
        raise NotImplementedError
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        raise NotImplementedError


class KeyRotationRepository(Protocol):
    """Persistence for dual key-pair rotations."""

    def save(self, entity: KeyRotationDTO) -> KeyRotationDTO:
        """Execute the save operation."""
        raise NotImplementedError
    def find_all(self) -> List[KeyRotationDTO]:
        """Execute the find all operation."""
        raise NotImplementedError
    def find_by_id(self, entity_id: str) -> Optional[KeyRotationDTO]:
        """Execute the find by id operation."""
        raise NotImplementedError
    def find_active_by_user(self, user_name: str) -> Optional[KeyRotationDTO]:
        """Execute the find active by user operation."""
        raise NotImplementedError
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        raise NotImplementedError


class ServiceAccountRegistryRepository(Protocol):
    """Persistence for service-account governance metadata."""

    def save(self, entity: ServiceAccountRegistrationDTO) -> ServiceAccountRegistrationDTO:
        """Execute the save operation."""
        raise NotImplementedError
    def find_all(self) -> List[ServiceAccountRegistrationDTO]:
        """Execute the find all operation."""
        raise NotImplementedError
    def find_by_id(self, entity_id: str) -> Optional[ServiceAccountRegistrationDTO]:
        """Execute the find by id operation."""
        raise NotImplementedError
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        raise NotImplementedError


# ============================================================================
# GATEWAY PROTOCOLS (implemented per provider in the infrastructure layer)
# ============================================================================


class UserProvisioningGateway(Protocol):
    """Renders and executes identity-creation statements on the target engine."""

    provider: str

    def render_create_user(
        self, request: ProvisioningRequestDTO, archetype: ProvisioningArchetypeDTO
    ) -> List[DdlStatementDTO]:
        """Statements creating the identity with archetype defaults applied."""
        raise NotImplementedError

    def render_attribute_tags(
        self, user_name: str, tags: Mapping[str, str]
    ) -> List[DdlStatementDTO]:
        """Statements synchronising IdP attributes into engine metadata."""
        raise NotImplementedError

    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Run statements in order, stopping at the first failure."""
        raise NotImplementedError

    def find_identity_collisions(
        self, user_name: str, email: str
    ) -> List[IdentityCollisionDTO]:
        """Existing identities that look like the same person."""
        raise NotImplementedError


class UserLifecycleGateway(Protocol):
    """Catalog inspection and DDL for the offboarding lifecycle."""

    provider: str

    def list_owned_objects(self, user_name: str) -> List[OwnedObjectDTO]:
        """Execute the list owned objects operation."""
        raise NotImplementedError
    def list_granted_roles(self, user_name: str) -> List[str]:
        """Execute the list granted roles operation."""
        raise NotImplementedError
    def list_active_sessions(self, user_name: str) -> List[ActiveSessionDTO]:
        """Execute the list active sessions operation."""
        raise NotImplementedError
    def render_soft_lock(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render soft lock operation."""
        raise NotImplementedError
    def render_abort_sessions(
        self, sessions: Sequence[ActiveSessionDTO]
    ) -> List[DdlStatementDTO]:
        """Render statements that abort the supplied active sessions."""
        raise NotImplementedError
    def render_revoke_roles(
        self, user_name: str, roles: Sequence[str]
    ) -> List[DdlStatementDTO]:
        """Render statements that revoke roles from a user."""
        raise NotImplementedError
    def render_transfer_ownership(
        self, objects: Sequence[OwnedObjectDTO]
    ) -> List[DdlStatementDTO]:
        """Render statements that transfer ownership of objects."""
        raise NotImplementedError
    def render_drop_user(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render drop user operation."""
        raise NotImplementedError
    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Execute the execute operation."""
        raise NotImplementedError


class UserCredentialGateway(Protocol):
    """Credential inspection and dual-key rotation DDL."""

    provider: str

    def describe_credentials(self, user_name: str) -> Optional[NativeCredentialFactsDTO]:
        """Execute the describe credentials operation."""
        raise NotImplementedError
    def describe_all_credentials(self) -> List[NativeCredentialFactsDTO]:
        """Execute the describe all credentials operation."""
        raise NotImplementedError
    def render_stage_secondary_key(
        self, user_name: str, public_key: str
    ) -> List[DdlStatementDTO]:
        """Render statements that stage a secondary credential key."""
        raise NotImplementedError
    def render_promote_secondary_key(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render promote secondary key operation."""
        raise NotImplementedError
    def render_revoke_secondary_key(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render revoke secondary key operation."""
        raise NotImplementedError
    def render_force_password_change(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render force password change operation."""
        raise NotImplementedError
    def render_revoke_pat(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render revoke pat operation."""
        raise NotImplementedError
    def verify_secondary_key(self, user_name: str) -> bool:
        """Execute the verify secondary key operation."""
        raise NotImplementedError
    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Execute the execute operation."""
        raise NotImplementedError


class UserNetworkPolicyGateway(Protocol):
    """Network-perimeter DDL used to isolate partner identities."""

    provider: str

    def render_network_policy(
        self, policy_name: str, allowed_cidrs: Sequence[str]
    ) -> List[DdlStatementDTO]:
        """Render a network policy for the supplied CIDR ranges."""
        raise NotImplementedError
    def render_bind_network_policy(
        self, user_name: str, policy_name: str
    ) -> List[DdlStatementDTO]:
        """Render statements that bind a network policy to a user."""
        raise NotImplementedError
    def render_disable_user(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render disable user operation."""
        raise NotImplementedError
    def list_masked_roles(self) -> List[str]:
        """Execute the list masked roles operation."""
        raise NotImplementedError
    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Execute the execute operation."""
        raise NotImplementedError


class ServiceAccountGateway(Protocol):
    """Catalog facts and remediation DDL for non-human identities."""

    provider: str

    def list_non_human_identities(self) -> List[NativeCredentialFactsDTO]:
        """Execute the list non human identities operation."""
        raise NotImplementedError
    def list_interactive_logins(self, days: int = 30) -> List[InteractiveLoginDTO]:
        """Execute the list interactive logins operation."""
        raise NotImplementedError
    def get_credit_consumption(self, days: int = 30) -> Dict[str, float]:
        """Execute the get credit consumption operation."""
        raise NotImplementedError
    def list_granted_roles(self, user_name: str) -> List[str]:
        """Execute the list granted roles operation."""
        raise NotImplementedError
    def render_convert_to_key_pair(
        self, user_name: str, public_key: str
    ) -> List[DdlStatementDTO]:
        """Render statements that convert an identity to key-pair access."""
        raise NotImplementedError
    def render_block_browser_logins(
        self, user_name: str, policy_name: str
    ) -> List[DdlStatementDTO]:
        """Render statements that block browser logins for a user."""
        raise NotImplementedError
    def render_classify_as_service(self, user_name: str) -> List[DdlStatementDTO]:
        """Execute the render classify as service operation."""
        raise NotImplementedError
    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Execute the execute operation."""
        raise NotImplementedError

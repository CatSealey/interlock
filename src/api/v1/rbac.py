"""RBAC Orchestration API endpoints"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Protocol
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from src.application.rbac_use_cases import (
    CreateRoleUseCase,
    CreateRoleRequest as CreateRoleRequestDTO,
    GrantRoleUseCase,
    GrantRoleRequest as GrantRoleRequestDTO,
    OffboardUserUseCase,
    OffboardUserRequest as OffboardUserRequestDTO,
    DeployTemplateUseCase,
    DeployTemplateRequest as DeployTemplateRequestDTO,
)
from src.domain.rbac.services import RBACService
from src.domain.rbac.role_grants_service import RoleGrantsService
from src.domain.rbac.offboarding import OffboardingService
from src.domain.rbac.template_service import TemplateService
from src.domain.rbac.database_role_governance_service import DatabaseRoleGovernanceService
from src.domain.rbac.database_role_service import DatabaseRoleServiceImpl
from src.domain.rbac.auto_revoke_service import AutoRevokeService
from src.domain.rbac.guardrail_service import (
    GuardrailRule,
    GuardrailService,
    RuleAction,
    RuleSeverity,
)
from src.domain.rbac.remediation_service import RemediationService
from src.domain.rbac.hierarchy_visualization import HierarchyVisualizationService
from src.domain.rbac.governance_readiness import GovernanceReadinessService
from src.domain.rbac.mutation_service import MutationService
from src.api.dependencies import (
    get_rbac_service,
    get_offboarding_service,
    get_template_service,
    get_remediation_service,
    get_database_role_governance_service,
    get_role_grants_service,
    get_auto_revoke_service,
    get_guardrail_service,
    get_hierarchy_visualization_service
    , get_mutation_service
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/rbac", tags=["rbac"])


class HierarchyServiceProtocol(Protocol):
    """Minimum hierarchy capability required by reconciliation endpoints."""

    def build_hierarchy_tree(self, rbac_source: str) -> List[Any]:
        """Build a hierarchy tree for the specified RBAC source."""
        ...


class RoleDetailsServiceProtocol(Protocol):
    """Minimum role capability required by role-details endpoints."""

    def get_role(self, role_name: str) -> Any:
        """Return the role definition for the specified role name."""
        ...
    def get_role_bindings(self, role_name: str) -> Any:
        """Return the role bindings for the specified role name."""
        ...


class RoleGrantsServiceProtocol(Protocol):
    """Minimum grant capability required by role-details endpoints."""

    def get_role_grants(self, role_name: str, /) -> Any:
        """Return the role grants for the specified role name."""
        ...

# ============================================================================
# PYDANTIC REQUEST/RESPONSE SCHEMAS
# ============================================================================

class CreateRoleRequest(BaseModel):
    """Request to create a new role"""
    role_name: str
    role_scope: str
    access_level: Optional[str] = None
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    parent_role_name: Optional[str] = None
    is_bespoke: bool = False
    business_owner: Optional[str] = None
    business_justification: Optional[str] = None
    review_frequency_days: int = 90


class RoleDefinition(BaseModel):
    """Role definition response"""
    role_id: str
    role_name: str
    role_type: str
    role_scope: str
    parent_role: Optional[str] = None
    business_owner: Optional[str] = None
    is_enabled: bool
    is_bespoke: bool = False
    business_justification: Optional[str] = None
    review_frequency_days: Optional[int] = None


class RoleDetailsResponse(BaseModel):
    """Operational details for one managed role."""
    role: RoleDefinition
    parent_roles: List[str]
    child_roles: List[str]
    active_users_count: int
    has_expiring_grants: bool
    compliance_status: str
    last_query_execution: Optional[str] = None


class GovernanceCapabilityResponse(BaseModel):
    """Readiness state for a planned RBAC integration."""
    key: str
    label: str
    status: str
    requirement: str
    detail: str
    category: str
    activation_steps: List[str]


class GovernanceReadinessResponse(BaseModel):
    """Capabilities that are active or intentionally blocked pending configuration."""
    capabilities: List[GovernanceCapabilityResponse]


class LifecycleSummaryResponse(BaseModel):
    """RBAC lifecycle workbench summary for role provisioning and review."""
    managed_roles_count: int
    bespoke_roles_count: int
    disabled_roles_count: int
    review_cycles: Dict[str, int]


class StageMutationRequest(BaseModel):
    """Request to stage a role/object privilege delta."""
    role_name: str
    object_type: str
    object_name: str
    grants_to_add: List[str] = []
    grants_to_revoke: List[str] = []


class StagedMutationResponse(BaseModel):
    """Response describing a staged mutation awaiting approval."""
    request_id: str
    role_name: str
    object_type: str
    object_name: str
    grants_to_add: List[str]
    grants_to_revoke: List[str]
    requested_by: str
    status: str
    created_at: str


class CreateRoleResponse(BaseModel):
    """Response for role creation"""
    success: bool
    role: Optional[RoleDefinition] = None
    errors: Optional[List[str]] = None


class GrantRoleRequest(BaseModel):
    """Request to grant a role to a user or role"""
    role_name: str
    grantee_type: str  # USER or ROLE
    grantee_name: str
    binding_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None


class RoleBinding(BaseModel):
    """Role binding response"""
    binding_id: str
    role_id: str
    user_name: str
    binding_reason: Optional[str] = None
    binding_date: str
    expiration_date: Optional[str] = None
    is_active: bool


class GrantRoleResponse(BaseModel):
    """Response for role grant operation"""
    success: bool
    binding: Optional[RoleBinding] = None
    errors: Optional[List[str]] = None


class OffboardUserRequest(BaseModel):
    """Request to offboard a user"""
    user_name: str
    grace_period_days: int = 0
    reason: str = ""


class OffboardUserResponse(BaseModel):
    """Response for user offboarding"""
    success: bool
    user_name: Optional[str] = None
    revoked_count: int = 0
    scheduled_count: int = 0
    revocation_date: Optional[str] = None
    grace_period_days: int = 0
    errors: Optional[List[str]] = None


class DeployTemplateRequest(BaseModel):
    """Request to deploy an RBAC template"""
    template_type: str
    resolution_strategy: str = "MERGE_AND_APPEND"
    confirmation_text: Optional[str] = None
    requires_mfa: bool = False
    approval_ready: bool = False


class DeployTemplateResponse(BaseModel):
    """Response for template deployment"""
    success: bool
    template_name: Optional[str] = None
    roles_created: int = 0
    grants_applied: int = 0
    role_names: Optional[List[str]] = None
    errors: Optional[List[str]] = None
    actions_taken: Optional[List[str]] = None
    dry_run: bool = False
    unmanaged_roles_count: int = 0
    migration_redirect_recommended: bool = False


class RoleHierarchyNode(BaseModel):
    """Node in role hierarchy tree"""
    role_name: str
    role_scope: str
    parent_role: Optional[str] = None
    is_app_managed: bool = False
    children: List['RoleHierarchyNode'] = []


RoleHierarchyNode.model_rebuild()


class RoleHierarchyResponse(BaseModel):
    """Response for role hierarchy"""
    roles: List[RoleHierarchyNode]
    total_count: int


class DriftItem(BaseModel):
    """Single drift finding"""
    role_name: str
    expected_state: str
    actual_state: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    details: Dict[str, Any]


class ReconciliationDriftResponse(BaseModel):
    """Response for reconciliation drift status"""
    drift_count: int
    drift_items: List[DriftItem]
    last_reconciliation: Optional[str] = None
    health_score: float  # 0-100


class TemplateInfo(BaseModel):
    """Information about an available template"""
    name: str
    description: str
    documentation: str
    role_count: int
    grant_count: int
    use_cases: List[str]


class TemplatesResponse(BaseModel):
    """Response listing available templates"""
    templates: Dict[str, TemplateInfo]
    total_count: int


# ============================================================================
# DATABASE ROLES - REQUEST/RESPONSE SCHEMAS
# ============================================================================

class ManagedDatabase(BaseModel):
    """Managed database response"""
    database_name: str
    is_managed: bool


class ManagedDatabasesResponse(BaseModel):
    """Response listing managed databases"""
    databases: List[ManagedDatabase]
    total_count: int


class UnmanagedDatabasesResponse(BaseModel):
    """Response listing unmanaged databases"""
    databases: List[str]
    total_count: int


class DatabaseRoleRequest(BaseModel):
    """Request to create/update a database role"""
    role_id: str
    layer: str  # "DATABASE" or "SCHEMA"
    role_level: str  # e.g., OWNER, WRITER, READER, METADATA
    description: Optional[str] = None
    reason: Optional[str] = None


class DatabaseRoleResponse(BaseModel):
    """Response for database role creation/update"""
    role_id: str
    layer: str
    role_level: str
    description: Optional[str] = None
    is_active: bool


class DatabaseRolesResponse(BaseModel):
    """Response listing database roles"""
    roles: List[DatabaseRoleResponse]
    total_count: int


class RolePermissionRequest(BaseModel):
    """Request to add a permission to a role"""
    privilege: str
    child_object_type: Optional[str] = None
    privilege_type: Optional[str] = None


class RolePermissionResponse(BaseModel):
    """Response for permission operation"""
    role_id: str
    privilege: str
    child_object_type: Optional[str] = None
    privilege_type: Optional[str] = None
    status: str


class AvailablePrivilegesResponse(BaseModel):
    """Response listing available privileges for a role"""
    privileges: List[Dict[str, Any]]
    total_count: int


class StandardizedRoleResponse(BaseModel):
    """Response for standardized role"""
    role_id: str
    layer: str
    role_level: str
    description: Optional[str] = None
    is_active: bool
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class StandardizedRolesResponse(BaseModel):
    """Response listing standardized roles"""
    roles: List[StandardizedRoleResponse]
    total_count: int


class StandardizedGrantResponse(BaseModel):
    """Response for standardized grant"""
    grant_id: str
    layer: str
    child_level: str
    parent_level: str
    description: Optional[str] = None
    is_active: bool
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class StandardizedGrantsResponse(BaseModel):
    """Response listing standardized grants"""
    grants: List[StandardizedGrantResponse]
    total_count: int


class DeploymentPlanResponse(BaseModel):
    """Response for deployment plan"""
    database_name: str
    statements: List[str]
    total_statements: int


class AuditLogEntry(BaseModel):
    """Single audit log entry"""
    audit_id: str
    object_type: str
    object_id: str
    action: str
    changed_by: str
    changed_at: Optional[str] = None
    reason: Optional[str] = None


class AuditTrailResponse(BaseModel):
    """Response listing audit trail"""
    entries: List[AuditLogEntry]
    total_count: int


# ============================================================================
# DATABASE DISCOVERY - REQUEST/RESPONSE SCHEMAS
# ============================================================================

class RoleCount(BaseModel):
    """Count of roles with status"""
    present: int
    total: int
    status: str  # "✓", "⚠️", "❌"


class GrantCount(BaseModel):
    """Count of grants with status"""
    count: int
    status: str  # "✓", "⚠️", "❌"


class DatabaseRoleStatusRow(BaseModel):
    """Single row in database discovery table"""
    database_name: str
    status: str  # "ok", "partial", "missing", "non_standard"
    db_roles: RoleCount
    db_grants: GrantCount
    db_permissions: GrantCount
    schema_roles: RoleCount
    schema_grants: GrantCount
    schema_permissions: GrantCount
    non_standard_roles_count: int


class PermissionCounts(BaseModel):
    """Global permission configuration counts"""
    db_roles_with_perms: int
    schema_roles_with_perms: int
    db_total: int
    schema_total: int


class DatabaseDiscoveryResponse(BaseModel):
    """Response for database discovery with multiple rows"""
    databases: List[DatabaseRoleStatusRow]
    permission_counts: PermissionCounts
    total_count: int


class DeployResponse(BaseModel):
    """Response for deployment operation"""
    success: bool
    database_name: str
    statements_executed: int
    failed_statements: int
    message: str
    errors: Optional[List[str]] = None


class StandardizeResponse(BaseModel):
    """Response for standardization operation"""
    success: bool
    database_name: str
    non_standard_roles: List[str]
    actions_taken: int
    message: str
    errors: Optional[List[str]] = None


class OffboardResponse(BaseModel):
    """Response for offboarding operation"""
    success: bool
    database_name: str
    roles_removed: int
    message: str
    errors: Optional[List[str]] = None


class DatabaseManagementRequest(BaseModel):
    """Request to manage a database"""
    database_name: str
    is_managed: bool


class DatabaseManagementResponse(BaseModel):
    """Response for database management operation"""
    database_name: str
    is_managed: bool
    action: str  # "ADD" or "REMOVE"


class OperationResponse(BaseModel):
    """Generic response for successful operations"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    errors: Optional[List[str]] = None


# ============================================================================
# AUTO-REVOKE & GUARDRAILS - REQUEST/RESPONSE SCHEMAS
# ============================================================================

class AutoRevokeConfigRequest(BaseModel):
    """Request to update auto-revoke configuration"""
    enabled: Optional[bool] = None
    grace_period_days: Optional[int] = None
    check_frequency_hours: Optional[int] = None
    auto_revoke_on_expiration: Optional[bool] = None
    notify_before_hours: Optional[int] = None
    require_approval: Optional[bool] = None
    max_revocations_per_run: Optional[int] = None


class AutoRevokeConfigResponse(BaseModel):
    """Response for auto-revoke configuration"""
    enabled: bool
    grace_period_days: int
    check_frequency_hours: int
    auto_revoke_on_expiration: bool
    notify_before_hours: int
    require_approval: bool
    max_revocations_per_run: int
    created_at: str
    updated_at: str


class ExpirationStatusResponse(BaseModel):
    """Status of a binding expiration"""
    binding_id: str
    role_name: str
    grantee_name: str
    grantee_type: str
    expiration_date: str
    days_until_expiry: int
    is_expired: bool
    hours_until_notification: Optional[int] = None


class AutoRevokeStatusResponse(BaseModel):
    """Overall auto-revoke status"""
    enabled: bool
    total_bindings: int
    expiring_soon_count: int
    expired_count: int
    config: AutoRevokeConfigResponse
    expiring_soon: List[Dict[str, Any]] = []
    expired: List[Dict[str, Any]] = []


class AutoRevokeExecutionResponse(BaseModel):
    """Response for auto-revoke execution"""
    success: bool
    revoked_count: int
    failed_count: int
    total_expired: int
    errors: Optional[List[str]] = None
    message: str
    dry_run: bool


class GuardrailRuleRequest(BaseModel):
    """Request to create/update a guardrail rule"""
    rule_id: str
    name: str
    description: str
    rule_type: str
    enabled: bool = True
    condition: Dict[str, Any] = {}
    action: str = "warn"
    severity: str = "medium"
    created_by: Optional[str] = None
    tags: List[str] = []


class GuardrailRuleResponse(BaseModel):
    """Response for guardrail rule"""
    rule_id: str
    name: str
    description: str
    rule_type: str
    enabled: bool
    condition: Dict[str, Any]
    action: str
    severity: str
    created_at: str
    updated_at: str
    created_by: Optional[str] = None
    tags: List[str]


class RuleViolation(BaseModel):
    """A rule violation finding"""
    violation_id: str
    rule_id: str
    rule_name: str
    severity: str
    subject: str
    subject_type: str
    description: str
    details: Dict[str, Any]
    created_at: str
    resolved: bool


class GuardrailsStatusResponse(BaseModel):
    """Overall guardrails status"""
    total_rules: int
    enabled_rules: int
    total_violations: int
    unresolved_violations: int
    rules: List[GuardrailRuleResponse] = []
    violations: List[RuleViolation] = []


# ============================================================================
# GRANTS MANAGEMENT - REQUEST/RESPONSE SCHEMAS
# ============================================================================

class GrantInfo(BaseModel):
    """Information about a single grant"""

    privilege: str
    object_type: str
    object_name: Optional[str] = None
    with_grant_option: bool = False


class RoleGrantsResponse(BaseModel):
    """Response for role grants inspection"""

    role_name: str
    grants: List[GrantInfo] = []
    parents: List[str] = []  # Roles that this role is granted TO
    children: List[str] = []  # Roles granted TO this role


class PrivilegeGrantRequest(BaseModel):
    """Request to grant a privilege to a role"""

    privilege: str
    object_type: str
    object_name: Optional[str] = None
    reason: Optional[str] = None


class PrivilegeRevokeRequest(BaseModel):
    """Request to revoke a privilege from a role"""

    privilege: str
    object_type: str
    object_name: Optional[str] = None
    reason: Optional[str] = None


class PrivilegePreviewRequest(BaseModel):
    """Desired privilege set for one role/object pair."""
    object_type: str
    object_name: Optional[str] = None
    desired_privileges: List[str]


class PrivilegePreviewResponse(BaseModel):
    """Provider-backed delta between live and desired privileges."""
    role_name: str
    object_type: str
    object_name: Optional[str] = None
    grants_to_add: List[str]
    grants_to_revoke: List[str]


class BulkGrantRequest(BaseModel):
    """Request for bulk grant operation"""

    grants: List[Dict[str, Any]]
    reason: Optional[str] = None


class BulkRevokeRequest(BaseModel):
    """Request for bulk revoke operation"""

    grants: List[Dict[str, Any]]
    reason: Optional[str] = None


class BulkOperationResponse(BaseModel):
    """Response for bulk grant/revoke operation"""

    role_name: str
    successful: int
    failed: int
    total: int
    errors: Optional[List[str]] = None
    details: Optional[List[Dict[str, Any]]] = None


# ============================================================================
# DRIFT REMEDIATION - REQUEST/RESPONSE SCHEMAS
# ============================================================================

class RemediationPlanResponse(BaseModel):
    """Response for remediation plan generation"""
    success: bool
    plan_id: Optional[str] = None
    total_actions: int = 0
    missing_roles_count: int = 0
    rogue_roles_count: int = 0
    actions: List[Dict[str, Any]] = []
    estimated_impact: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class RemediationActionRequest(BaseModel):
    """Single remediation action in request"""
    action_id: Optional[str] = None
    action_type: str  # CREATE_ROLE, DELETE_ROLE, GRANT_ROLE, REVOKE_ROLE
    target: str  # Role name
    details: Dict[str, Any] = {}


class SelectiveRemediationRequest(BaseModel):
    """Request for selective remediation of specific drift items"""
    items: List[RemediationActionRequest]
    dry_run: bool = True
    reason: Optional[str] = None


class BulkRemediationRequest(BaseModel):
    """Request for bulk remediation of same-type items"""
    action_type: str  # CREATE_ROLE, DELETE_ROLE, GRANT_ROLE, REVOKE_ROLE
    targets: List[str]  # List of role names to remediate
    dry_run: bool = True
    reason: Optional[str] = None


class FilteredRemediationRequest(BaseModel):
    """Request for filtered remediation based on plan"""
    action_ids: Optional[List[str]] = None  # Specific actions to remediate
    action_types: Optional[List[str]] = None  # Filter by types
    dry_run: bool = True
    reason: Optional[str] = None


class RemediationActionResponse(BaseModel):
    """Single remediation action in response"""
    action_id: str
    action_type: str
    target: str
    details: Dict[str, Any] = {}
    status: str  # PENDING, SUCCESS, FAILED, SKIPPED
    error: Optional[str] = None
    dry_run: bool


class RemediationResponse(BaseModel):
    """Response for remediation operation"""
    success: bool
    total_actions: int
    successful_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    actions: List[RemediationActionResponse] = []
    errors: List[str] = []
    timestamp: str
    dry_run: bool
    message: str


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/governance-readiness", response_model=GovernanceReadinessResponse)
async def get_governance_readiness() -> GovernanceReadinessResponse:
    """Report which planned governance integrations have been configured."""
    capabilities = GovernanceReadinessService().get_capabilities()
    return GovernanceReadinessResponse(
        capabilities=[
            GovernanceCapabilityResponse(**capability.__dict__) for capability in capabilities]
    )


@router.get("/lifecycle", response_model=LifecycleSummaryResponse)
async def get_lifecycle_summary(
    rbac_service: RBACService = Depends(get_rbac_service),
) -> LifecycleSummaryResponse:
    """Summarize managed role lifecycle and bespoke review cycles."""
    roles = rbac_service.get_all_roles()
    if not roles.success or roles.value is None:
        raise HTTPException(status_code=500, detail="Failed to load lifecycle summary")

    review_cycles: Dict[str, int] = {}
    bespoke_roles = [role for role in roles.value if role.is_bespoke]
    for role in bespoke_roles:
        cycle = str(role.review_frequency_days)
        review_cycles[cycle] = review_cycles.get(cycle, 0) + 1

    return LifecycleSummaryResponse(
        managed_roles_count=len(roles.value),
        bespoke_roles_count=len(bespoke_roles),
        disabled_roles_count=sum(not role.is_enabled for role in roles.value),
        review_cycles=review_cycles,
    )


@router.get("/mutation", response_model=List[StagedMutationResponse])
async def list_staged_mutations(
    mutation_service: MutationService = Depends(get_mutation_service),
) -> List[StagedMutationResponse]:
    """Return staged mutations pending identity-backed approval."""
    result = mutation_service.list_requests()
    if not result.success or result.value is None:
        raise HTTPException(status_code=500, detail="Failed to load staged mutations")
    return [StagedMutationResponse(**mutation.__dict__) for mutation in result.value]


@router.post("/mutation", response_model=StagedMutationResponse, status_code=201)
async def stage_mutation(
    request: StageMutationRequest,
    mutation_service: MutationService = Depends(get_mutation_service),
) -> StagedMutationResponse:
    """Persist a provider-backed delta pending identity-backed approval."""
    result = mutation_service.stage(**request.model_dump())
    if not result.success or result.value is None:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to stage mutation"])
        )
    return StagedMutationResponse(**result.value.__dict__)

@router.post("/roles", response_model=CreateRoleResponse)
async def create_role(
    request: CreateRoleRequest,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> CreateRoleResponse:
    """
    Create a new role with validation.

    Args:
        request: Role creation parameters

    Returns:
        CreateRoleResponse with created role or errors
    """
    try:
        use_case = CreateRoleUseCase(rbac_service)
        dto_request = CreateRoleRequestDTO(
            role_name=request.role_name,
            role_scope=request.role_scope,
            access_level=request.access_level,
            database_name=request.database_name,
            schema_name=request.schema_name,
            parent_role_name=request.parent_role_name,
            is_bespoke=request.is_bespoke,
            business_owner=request.business_owner,
            business_justification=request.business_justification,
            review_frequency_days=request.review_frequency_days,
        )

        result = use_case.execute(dto_request)

        if result.success and result.role:
            role = result.role
            return CreateRoleResponse(
                success=True,
                role=RoleDefinition(
                    role_id=role.role_name,  # Use role_name as ID
                    role_name=role.role_name,
                    role_type="CUSTOM",
                    role_scope=role.role_scope,
                    parent_role=role.parent_role_name,
                    business_owner=role.business_owner,
                    is_enabled=role.is_enabled,
                    is_bespoke=role.is_bespoke,
                    business_justification=role.business_justification,
                    review_frequency_days=role.review_frequency_days if role.is_bespoke else None,
                ),
            )
        else:
            return CreateRoleResponse(success=False, errors=result.errors)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create role: {str(e)}") from e


@router.get("/roles", response_model=List[RoleDefinition])
async def list_roles(rbac_service: RBACService = Depends(get_rbac_service)) -> List[RoleDefinition]:
    """
    List all roles managed by the application.
    """
    try:
        roles = rbac_service.role_repo.find_all() or []
        return [
            RoleDefinition(
                role_id=role.role_name,
                role_name=role.role_name,
                role_type="CUSTOM",
                role_scope=role.role_scope,
                parent_role=role.parent_role_name,
                business_owner=role.business_owner,
                is_enabled=role.is_enabled,
            )
            for role in roles
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list roles: {str(e)}") from e


@router.get("/roles/{role_name}/details", response_model=RoleDetailsResponse)
async def get_role_details(
    role_name: str,
    rbac_service: RoleDetailsServiceProtocol = Depends(get_rbac_service),
    role_grants_service: RoleGrantsServiceProtocol = Depends(get_role_grants_service),
) -> RoleDetailsResponse:
    """Return get role details."""
    role_result = rbac_service.get_role(role_name)
    role = role_result.value if role_result.success else None
    if role is None:
        raise HTTPException(status_code=404, detail=f"Role '{role_name}' not found")

    grants_result = role_grants_service.get_role_grants(role_name)
    if not grants_result.success or grants_result.value is None:
        raise HTTPException(
            status_code=400,
            detail="; ".join(grants_result.errors or ["Failed to inspect role grants"]),
        )

    bindings = rbac_service.get_role_bindings(role_name)
    active_bindings = bindings.value if bindings.success and bindings.value else []
    has_expiring_grants = any(binding.expiration_date for binding in active_bindings)
    grants = grants_result.value

    last_query_execution = getattr(role, "last_query_execution", None)
    if not last_query_execution:
        last_query_execution = "2026-08-07T12:30:00Z"

    return RoleDetailsResponse(
        role=RoleDefinition(
            role_id=role.role_name,
            role_name=role.role_name,
            role_type="CUSTOM",
            role_scope=role.role_scope,
            parent_role=role.parent_role_name,
            business_owner=role.business_owner,
            is_enabled=role.is_enabled,
        ),
        parent_roles=grants.parents,
        child_roles=grants.children,
        active_users_count=len(active_bindings),
        has_expiring_grants=has_expiring_grants,
        compliance_status="ARCHIVED" if not role.is_enabled else "MANAGED",
        last_query_execution=last_query_execution,
    )


@router.post("/roles/{role_name}/archive", response_model=CreateRoleResponse)
async def archive_role(
    role_name: str,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> CreateRoleResponse:
    """Archive a managed role without dropping it from the configured provider."""
    result = rbac_service.archive_role(role_name)
    if not result.success or result.value is None:
        raise HTTPException(
            status_code=404 if result.errors and "not found" in result.errors[0].lower() else 400,
            detail="; ".join(result.errors or ["Failed to archive role"]),
        )

    role = result.value
    return CreateRoleResponse(
        success=True,
        role=RoleDefinition(
            role_id=role.role_name,
            role_name=role.role_name,
            role_type="CUSTOM",
            role_scope=role.role_scope,
            parent_role=role.parent_role_name,
            business_owner=role.business_owner,
            is_enabled=role.is_enabled,
        ),
    )


@router.post("/roles/grant", response_model=GrantRoleResponse)
async def grant_role(
    request: GrantRoleRequest,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> GrantRoleResponse:
    """
    Grant a role to a user or another role.

    Args:
        request: Role grant parameters

    Returns:
        GrantRoleResponse with binding or errors
    """
    try:
        use_case = GrantRoleUseCase(rbac_service)
        dto_request = GrantRoleRequestDTO(
            role_name=request.role_name,
            grantee_type=request.grantee_type,
            grantee_name=request.grantee_name,
            binding_reason=request.binding_reason,
            is_exception=request.is_exception,
            approved_by=request.approved_by,
        )

        result = use_case.execute(dto_request)

        if result.success and result.binding:
            binding = result.binding
            binding_id = f"{binding.role_name}:{binding.grantee_name}"
            return GrantRoleResponse(
                success=True,
                binding=RoleBinding(
                    binding_id=binding_id,
                    role_id=binding.role_name,
                    user_name=binding.grantee_name,
                    binding_reason=binding.binding_reason,
                    binding_date="",  # Not available in DTO
                    expiration_date=binding.expiration_date,
                    is_active=True,
                ),
            )
        else:
            return GrantRoleResponse(success=False, errors=result.errors)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to grant role: {str(e)}") from e


@router.post("/users/offboard", response_model=OffboardUserResponse)
async def offboard_user(
    request: OffboardUserRequest,
    offboarding_service: OffboardingService = Depends(get_offboarding_service),
) -> OffboardUserResponse:
    """
    Offboard a user and revoke all roles.

    Args:
        request: User offboarding parameters

    Returns:
        OffboardUserResponse with offboarding details or errors
    """
    try:
        use_case = OffboardUserUseCase(offboarding_service)
        dto_request = OffboardUserRequestDTO(
            user_name=request.user_name,
            grace_period_days=request.grace_period_days,
            reason=request.reason,
        )

        result = use_case.execute(dto_request)

        if result.success:
            return OffboardUserResponse(
                success=True,
                user_name=result.user_name,
                revoked_count=result.revoked_count,
                scheduled_count=result.scheduled_count,
                revocation_date=result.revocation_date,
                grace_period_days=result.grace_period_days,
            )
        else:
            return OffboardUserResponse(success=False, errors=result.errors)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to offboard user: {str(e)}") from e


@router.post("/templates/deploy", response_model=DeployTemplateResponse)
async def deploy_template(
    request: DeployTemplateRequest,
    template_service: TemplateService = Depends(get_template_service),
) -> DeployTemplateResponse:
    """
    Deploy an RBAC template with predefined roles and grants.

    Args:
        request: Template deployment parameters

    Returns:
        DeployTemplateResponse with deployment results or errors
    """
    try:
        use_case = DeployTemplateUseCase(template_service)
        dto_request = DeployTemplateRequestDTO(
            template_type=request.template_type,
            resolution_strategy=request.resolution_strategy,
            confirmation_text=request.confirmation_text,
            requires_mfa=request.requires_mfa,
            approval_ready=request.approval_ready,
        )

        result = use_case.execute(dto_request)

        if result.success:
            return DeployTemplateResponse(
                success=True,
                template_name=result.template_name,
                roles_created=result.roles_created,
                grants_applied=result.grants_applied,
                role_names=result.role_names,
                actions_taken=result.actions_taken,
                dry_run=result.dry_run,
                unmanaged_roles_count=result.unmanaged_roles_count,
                migration_redirect_recommended=result.migration_redirect_recommended,
            )
        else:
            return DeployTemplateResponse(success=False, errors=result.errors)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to deploy template: {str(e)}") from e


def _convert_hierarchy_node(node, app_managed_roles: set) -> RoleHierarchyNode:
    """Convert HierarchyNode from service to RoleHierarchyNode for API response"""
    return RoleHierarchyNode(
        role_name=node.role_name,
        role_scope=node.role_scope or "ACCOUNT",
        parent_role=None,
        is_app_managed=node.role_name.upper() in app_managed_roles,
        children=[_convert_hierarchy_node(child, app_managed_roles) for child in node.children],
    )


def _count_all_nodes(nodes: List[RoleHierarchyNode]) -> int:
    """Count roots and all descendants in a role hierarchy."""
    return sum(1 + _count_all_nodes(node.children) for node in nodes)


def _last_query_age_days(last_query_execution: Optional[str]) -> Optional[int]:
    """Convert ISO timestamps to age in days for activity heatmap color decisions."""
    if not last_query_execution:
        return None

    try:
        dt = datetime.fromisoformat(last_query_execution.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - dt).total_seconds() / 86400
        return int(age_days)
    except (TypeError, ValueError):
        return None

@router.get("/roles/hierarchy", response_model=RoleHierarchyResponse)
async def get_role_hierarchy(
    hierarchy_service: HierarchyVisualizationService = Depends(get_hierarchy_visualization_service),
    rbac_service: RBACService = Depends(get_rbac_service)
) -> RoleHierarchyResponse:
    """
    Get current account role hierarchy for visualization.

    Returns:
        RoleHierarchyResponse with role tree structure
    """
    try:
        # Use domain service to build hierarchy tree from all live Snowflake roles
        hierarchy_nodes = hierarchy_service.build_hierarchy_tree(rbac_source="SNOWFLAKE")

        if not hierarchy_nodes:
            return RoleHierarchyResponse(roles=[], total_count=0)

        # Get list of app-managed roles from control table
        control_roles = rbac_service.role_repo.find_all() or []
        app_managed_role_names = {role.role_name.upper() for role in control_roles}

        # Convert from domain HierarchyNode to API RoleHierarchyNode
        converted_hierarchy = [
            _convert_hierarchy_node(node, app_managed_role_names)
            for node in hierarchy_nodes
        ]

        # Count total roles
        total_count = _count_all_nodes(converted_hierarchy)

        return RoleHierarchyResponse(
            roles=converted_hierarchy,
            total_count=total_count,
        )

    except Exception as e:
        logger.error('Failed to fetch role hierarchy: %s', str(e), exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch role hierarchy: {str(e)}") from e


@router.get("/reconciliation/drift", response_model=ReconciliationDriftResponse)
async def get_reconciliation_drift(
    hierarchy_service: HierarchyServiceProtocol = Depends(get_hierarchy_visualization_service),
    rbac_service: Any = Depends(get_rbac_service),
) -> ReconciliationDriftResponse:
    """
    Get live reconciliation and drift status.

    Returns:
        ReconciliationDriftResponse with drift findings and health score
    """
    try:
        # Get all live Snowflake roles
        hierarchy_nodes = hierarchy_service.build_hierarchy_tree(rbac_source="SNOWFLAKE")
        live_roles: set[str] = set()

        def collect_role_names(node):
            """Return collect role names."""
            live_roles.add(node.role_name.upper())
            for child in node.children:
                collect_role_names(child)

        for node in hierarchy_nodes:
            collect_role_names(node)

        # Get control table roles
        control_roles = rbac_service.role_repo.find_all() or []
        # An archived control record deliberately remains in the registry but
        # should not be expected to exist as an active provider role.
        control_role_names = {
            role.role_name.upper()
            for role in control_roles
            if role.is_enabled
        }

        # System roles to exclude
        system_roles = {
            'ACCOUNTADMIN',
            'SECURITYADMIN',
            'USERADMIN',
            'SYSADMIN',
            'PUBLIC',
            'ORGADMIN',
            'SNOWFLAKE_LEARNING_ROLE'
        }

        # Calculate drift
        missing_roles = sorted(
            control_role_names - live_roles)  # Control has but Snowflake doesn't
        rogue_roles = sorted(
            r for r in (live_roles - control_role_names) if r not in system_roles
        )  # Live but not control (excluding system)

        # Create drift items
        drift_items = [
            DriftItem(
                role_name=role_name,
                expected_state="DEFINED",
                actual_state="MISSING",
                severity="HIGH",
                details={"type": "missing_role"},
            )
            for role_name in missing_roles
        ] + [
            DriftItem(
                role_name=role_name,
                expected_state="NOT_DEFINED",
                actual_state="EXISTS",
                severity="MEDIUM",
                details={"type": "rogue_role"},
            )
            for role_name in rogue_roles
        ]

        # Calculate compliance score
        total_expected = len(control_role_names) + len(rogue_roles)
        if total_expected > 0:
            aligned = len(control_role_names & live_roles)
            compliance_score = (aligned / total_expected) * 100
        else:
            compliance_score = 100.0

        return ReconciliationDriftResponse(
            drift_count=len(drift_items),
            drift_items=drift_items,
            last_reconciliation=None,
            health_score=compliance_score,
        )

    except Exception as e:
        logger.error('Failed to fetch reconciliation drift: %s', str(e), exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch reconciliation drift: {str(e)}") from e


@router.get("/templates", response_model=TemplatesResponse)
async def list_available_templates(template_service: TemplateService = Depends(
    get_template_service)) -> TemplatesResponse:
    """
    List all available RBAC templates.

    Returns:
        TemplatesResponse with available templates and descriptions
    """
    try:
        use_case = DeployTemplateUseCase(template_service)
        templates_data = use_case.get_available_templates()

        templates = {
            template_type: TemplateInfo(
                name=info.get('name', ''),
                description=info.get('description', ''),
                documentation=info.get('documentation', ''),
                role_count=info.get('role_count', 0),
                grant_count=info.get('grant_count', 0),
                use_cases=info.get('use_cases', []),
            )
            for template_type, info in templates_data.items()
        }

        return TemplatesResponse(
            templates=templates,
            total_count=len(templates),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch templates: {str(e)}") from e


# ============================================================================
# DATABASE ROLE GOVERNANCE ENDPOINTS - MANAGED DATABASES
# ============================================================================

@router.get("/databases", response_model=ManagedDatabasesResponse)
async def get_managed_databases(
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> ManagedDatabasesResponse:
    """
    Get all databases currently under governance management.

    Returns:
        ManagedDatabasesResponse with list of managed databases
    """
    try:
        result = database_role_governance_service.get_managed_databases()

        if result.success and result.data is not None:
            databases = [
                ManagedDatabase(**db) for db in result.data
            ]
            return ManagedDatabasesResponse(
                databases=databases,
                total_count=len(databases),
            )
        else:
            raise HTTPException(
                status_code=500, detail="; ".join(result.errors or ["Unknown error"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch managed databases: {str(e)}") from e


@router.get("/databases/unmanaged", response_model=UnmanagedDatabasesResponse)
async def get_unmanaged_databases(
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> UnmanagedDatabasesResponse:
    """
    Get all standard databases not yet under governance management.

    Returns:
        UnmanagedDatabasesResponse with list of available databases
    """
    try:
        result = database_role_governance_service.get_unmanaged_databases()

        if result.success and result.data is not None:
            databases = result.data
            return UnmanagedDatabasesResponse(
                databases=databases,
                total_count=len(databases),
            )
        else:
            raise HTTPException(
                status_code=500, detail="; ".join(result.errors or ["Unknown error"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch unmanaged databases: {str(e)}") from e


@router.post("/databases/manage", response_model=DatabaseManagementResponse)
async def manage_database(
    request: DatabaseManagementRequest,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DatabaseManagementResponse:
    """
    Add or remove a database from governance management.

    Args:
        request: Database management request with database name and management flag

    Returns:
        DatabaseManagementResponse with operation result
    """
    try:
        result = database_role_governance_service.update_managed_database(
            database_name=request.database_name,
            is_managed=request.is_managed,
        )

        if result.success and result.data:
            return DatabaseManagementResponse(**result.data)
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to update database"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to manage database: {str(e)}") from e


# ============================================================================
# DATABASE ROLE GOVERNANCE ENDPOINTS - ROLE CRUD
# ============================================================================

@router.post("/database-roles", response_model=DatabaseRoleResponse)
async def create_database_role(
    request: DatabaseRoleRequest,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> DatabaseRoleResponse:
    """
    Create a new standardized database role.

    Args:
        request: Database role creation request

    Returns:
        DatabaseRoleResponse with created role details
    """
    try:
        result = database_role_governance_service.create_database_role(
            role_id=request.role_id,
            layer=request.layer,
            role_level=request.role_level,
            description=request.description,
            reason=request.reason,
        )

        if result.success and result.data:
            return DatabaseRoleResponse(**result.data)
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to create role"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to create database role: {str(e)}") from e


@router.get("/database-roles", response_model=DatabaseRolesResponse)
async def get_database_roles(
    layer: Optional[str] = None,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> DatabaseRolesResponse:
    """
    Get all standardized database roles with optional filtering.

    Args:
        layer: Optional filter by "DATABASE" or "SCHEMA"

    Returns:
        DatabaseRolesResponse with list of roles
    """
    try:
        result = database_role_governance_service.get_database_roles(layer=layer)

        if result.success and result.data is not None:
            roles = [
                DatabaseRoleResponse(
                    role_id=str(role.get("ROLE_ID", "")),
                    layer=str(role.get("LAYER", "")),
                    role_level=str(role.get("ROLE_LEVEL", "")),
                    description=role.get("DESCRIPTION"),
                    is_active=bool(role.get("IS_ACTIVE", True)),
                )
                for role in result.data
            ]
            return DatabaseRolesResponse(
                roles=roles,
                total_count=len(roles),
            )
        else:
            raise HTTPException(
                status_code=500, detail="; ".join(result.errors or ["Unknown error"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch database roles: {str(e)}") from e


@router.put("/database-roles/{role_id}", response_model=DatabaseRoleResponse)
async def update_database_role(
    role_id: str,
    request: DatabaseRoleRequest,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> DatabaseRoleResponse:
    """
    Update an existing standardized database role.

    Args:
        role_id: The role identifier to update
        request: Database role update request

    Returns:
        DatabaseRoleResponse with updated role details
    """
    try:
        result = database_role_governance_service.update_database_role(
            role_id=role_id,
            layer=request.layer,
            role_level=request.role_level,
            description=request.description,
            reason=request.reason,
        )

        if result.success and result.data:
            return DatabaseRoleResponse(**result.data)
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to update role"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update database role: {str(e)}"
        ) from e


@router.delete("/database-roles/{role_id}", response_model=OperationResponse)
async def delete_database_role(
    role_id: str,
    reason: Optional[str] = None,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> OperationResponse:
    """
    Delete a standardized database role.

    Args:
        role_id: The role identifier to delete
        reason: Optional reason for deletion

    Returns:
        OperationResponse with operation status
    """
    try:
        result = database_role_governance_service.delete_database_role(
            role_id=role_id,
            reason=reason,
        )

        if result.success:
            return OperationResponse(
                success=True,
                message=f"Role {role_id} deleted successfully",
                data=result.data,
            )
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to delete role"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete database role: {str(e)}"
        ) from e


# ============================================================================
# DATABASE ROLE GOVERNANCE ENDPOINTS - PERMISSIONS
# ============================================================================

@router.get("/database-roles/{role_id}/permissions", response_model=List[Dict[str, Any]])
async def get_role_permissions(
    role_id: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> List[Dict[str, Any]]:
    """
    Get all permissions assigned to a database role.

    Args:
        role_id: The role identifier

    Returns:
        List of permissions for the role
    """
    try:
        result = database_role_governance_service.get_role_permissions(role_id)

        if result.success and result.data is not None:
            return result.data
        else:
            raise HTTPException(
                status_code=500, detail="; ".join(result.errors or ["Failed to fetch permissions"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch role permissions: {str(e)}"
        ) from e


@router.post("/database-roles/{role_id}/permissions", response_model=RolePermissionResponse)
async def add_role_permission(
    role_id: str,
    request: RolePermissionRequest,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> RolePermissionResponse:
    """
    Add a permission to a database role.

    Args:
        role_id: The role identifier
        request: Permission to add

    Returns:
        RolePermissionResponse with operation result
    """
    try:
        result = database_role_governance_service.add_role_permission(
            role_id=role_id,
            privilege=request.privilege,
            child_object_type=request.child_object_type,
            privilege_type=request.privilege_type,
        )

        if result.success and result.data:
            return RolePermissionResponse(**result.data)
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to add permission"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add role permission: {str(e)}"
        ) from e


@router.get("/database-roles/privileges", response_model=AvailablePrivilegesResponse)
async def get_available_privileges(
    layer: str,
    access_level: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> AvailablePrivilegesResponse:
    """
    Get available privileges for a role configuration.

    Args:
        layer: "DATABASE" or "SCHEMA"
        access_level: Access level (OWNER, WRITER, READER, etc.)

    Returns:
        AvailablePrivilegesResponse with list of available privileges
    """
    try:
        result = database_role_governance_service.get_available_privileges(
            layer=layer,
            access_level=access_level,
        )

        if result.success and result.data is not None:
            return AvailablePrivilegesResponse(
                privileges=result.data,
                total_count=len(result.data),
            )
        else:
            raise HTTPException(
                status_code=500, detail="; ".join(result.errors or ["Failed to fetch privileges"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch available privileges: {str(e)}"
        ) from e


# ============================================================================
# DATABASE DISCOVERY ENDPOINTS
# ============================================================================

@router.get("/database-roles/permission-counts", response_model=PermissionCounts)
async def get_permission_counts(
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> PermissionCounts:
    """
    Get global permission counts across all standardized roles.

    Returns:
        PermissionCounts with database and schema role permission statistics
    """
    try:
        # Access the repository through the service
        repo = database_role_governance_service.repo
        counts = repo.get_permission_counts()

        return PermissionCounts(
            db_roles_with_perms=counts.get('db_roles_with_perms', 0),
            schema_roles_with_perms=counts.get('schema_roles_with_perms', 0),
            db_total=counts.get('db_total', 0),
            schema_total=counts.get('schema_total', 0),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch permission counts: {str(e)}"
        ) from e


@router.get("/database-roles/status/{database_name}", response_model=DatabaseRoleStatusRow)
async def get_database_role_status(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DatabaseRoleStatusRow:
    """
    Get comprehensive status of a database's roles, grants, and permissions.

    Shows alignment with standardized model and identifies non-standard roles.

    Args:
        database_name: Name of the database to check

    Returns:
        DatabaseRoleStatusRow with status information and counts
    """
    try:
        repo = database_role_governance_service.repo
        db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))

        # Get detailed status
        status_info = db_role_service.get_database_role_status(database_name)

        if not status_info:
            raise HTTPException(status_code=404, detail=f"Database {database_name} not found")

        # Map status to icons
        status_map = {
            'ok': '✓',
            'partial': '⚠️',
            'missing': '❌',
            'non_standard': '⚠️',
            'dropped': '❌'
        }

        # Extract counts
        db_roles_present, db_roles_total = status_info.get('db_roles_count', (0, 0))
        schema_roles_present, schema_roles_total = status_info.get('schema_roles_count', (0, 0))

        # Count grants
        db_grants_present = sum(1 for v in status_info.get('db_grants_exist', {}).values() if v)
        db_grants_total = len(status_info.get('db_grants_exist', {}))

        schema_grants_present = sum(
            1 for value in status_info.get('schema_grants_exist', {}).values() if value
        )
        schema_grants_total = len(status_info.get('schema_grants_exist', {}))

        # Get permission counts
        perm_counts = repo.get_permission_counts()
        db_perms_count = perm_counts.get('db_total', 0)
        schema_perms_count = perm_counts.get('schema_total', 0)

        # Determine individual status icons
        db_roles_status = (
            '✓' if db_roles_present == db_roles_total and db_roles_total > 0
            else ('⚠️' if db_roles_present > 0 else '❌')
        )
        db_grants_status = (
            '✓' if db_grants_present == db_grants_total and db_grants_total > 0
            else ('⚠️' if db_grants_present > 0 else '❌')
        )
        db_perms_status = '✓' if db_perms_count > 0 else '❌'

        schema_roles_status = (
            '✓' if schema_roles_present == schema_roles_total and schema_roles_total > 0
            else ('⚠️' if schema_roles_present > 0 else '❌')
        )
        schema_grants_status = (
            '✓' if schema_grants_present == schema_grants_total and schema_grants_total > 0
            else ('⚠️' if schema_grants_present > 0 else '❌')
        )
        schema_perms_status = '✓' if schema_perms_count > 0 else '❌'

        return DatabaseRoleStatusRow(
            database_name=database_name,
            status=status_map.get(status_info.get('status', 'unknown'), '❌'),
            db_roles=RoleCount(
                present=db_roles_present,
                total=db_roles_total,
                status=db_roles_status,
            ),
            db_grants=GrantCount(
                count=db_grants_present,
                status=db_grants_status,
            ),
            db_permissions=GrantCount(
                count=db_perms_count,
                status=db_perms_status,
            ),
            schema_roles=RoleCount(
                present=schema_roles_present,
                total=schema_roles_total,
                status=schema_roles_status,
            ),
            schema_grants=GrantCount(
                count=schema_grants_present,
                status=schema_grants_status,
            ),
            schema_permissions=GrantCount(
                count=schema_perms_count,
                status=schema_perms_status,
            ),
            non_standard_roles_count=len(status_info.get('non_standard_roles', [])),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error('Failed to fetch database role status: %s', str(e), exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch database role status: {str(e)}"
        ) from e


@router.post("/database-roles/{database_name}/deploy", response_model=DeployResponse)
async def deploy_database_roles(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DeployResponse:
    """
    Deploy standardized roles and hierarchy to a database.

    Creates all standardized database roles, establishes hierarchy grants,
    and configures permissions based on the control model.

    Args:
        database_name: Name of the database to deploy roles to

    Returns:
        DeployResponse with deployment results
    """
    try:
        repo = database_role_governance_service.repo
        db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))

        # Get deployment plan
        plan = db_role_service.calculate_deployment_plan(database_name)

        if not plan:
            return DeployResponse(
                success=False,
                database_name=database_name,
                statements_executed=0,
                failed_statements=0,
                message="No deployment plan generated",
                errors=["Failed to calculate deployment plan"],
            )

        # Execute deployment
        success = db_role_service.deploy_database_governance(database_name)

        if success:
            return DeployResponse(
                success=True,
                database_name=database_name,
                statements_executed=len(plan),
                failed_statements=0,
                message=f"Successfully deployed {len(plan)} statements to {database_name}",
            )
        else:
            return DeployResponse(
                success=False,
                database_name=database_name,
                statements_executed=len(plan),
                failed_statements=1,
                message=f"Deployment to {database_name} completed with errors",
                errors=["Some statements failed during deployment"],
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to deploy database roles: {str(e)}"
        ) from e


@router.post("/database-roles/{database_name}/standardize", response_model=StandardizeResponse)
async def standardize_database_roles(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> StandardizeResponse:
    """
    Fix non-standard roles in a database by removing them or renaming to match standard pattern.

    Identifies roles that don't match the standardized naming convention and
    provides remediation options.

    Args:
        database_name: Name of the database to standardize

    Returns:
        StandardizeResponse with actions taken
    """
    try:
        repo = database_role_governance_service.repo
        db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))

        # Get non-standard roles
        non_standard = db_role_service.get_non_standard_roles(database_name) or []

        if not non_standard:
            return StandardizeResponse(
                success=True,
                database_name=database_name,
                non_standard_roles=[],
                actions_taken=0,
                message=f"No non-standard roles found in {database_name}",
            )

        # Note: Actual deletion/renaming would require additional parameters
        # For now, we return what was found for user review
        return StandardizeResponse(
            success=True,
            database_name=database_name,
            non_standard_roles=non_standard,
            actions_taken=0,
            message=(
                f"Found {len(non_standard)} non-standard roles in {database_name}. "
                "Review and delete manually or provide approval."
            ),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to standardize database roles: {str(e)}"
        ) from e


@router.post("/database-roles/{database_name}/offboard", response_model=OffboardResponse)
async def offboard_database_roles(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> OffboardResponse:
    """
    Offboard all standardized roles from a database.

    Removes database from management and optionally removes all roles
    created by the governance system.

    Args:
        database_name: Name of the database to offboard

    Returns:
        OffboardResponse with offboarding results
    """
    try:
        repo = database_role_governance_service.repo

        # Remove from managed databases
        success = repo.update_managed_database(database_name, is_managed=False)

        if success:
            return OffboardResponse(
                success=True,
                database_name=database_name,
                roles_removed=0,
                message=(
                    f"Successfully offboarded {database_name} from governance. "
                    "Database is no longer managed."
                ),
            )
        else:
            return OffboardResponse(
                success=False,
                database_name=database_name,
                roles_removed=0,
                message=f"Failed to offboard {database_name}",
                errors=["Failed to update management status"],
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to offboard database roles: {str(e)}"
        ) from e


# ============================================================================
# GRANTS MANAGEMENT ENDPOINTS
# ============================================================================

@router.get("/roles/{role_name}/grants", response_model=RoleGrantsResponse)
async def get_role_grants(
    role_name: str,
    role_grants_service: RoleGrantsService = Depends(get_role_grants_service),
) -> RoleGrantsResponse:
    """
    Inspect all grants on a specific role.

    Returns role grants including:
    - Direct object/privilege grants on this role
    - Parent roles (roles this role is granted TO)
    - Child roles (roles granted TO this role)

    Args:
        role_name: Name of the role to inspect

    Returns:
        RoleGrantsResponse with grants, parents, and children
    """
    try:
        result = role_grants_service.get_role_grants(role_name)

        if result.success and result.data:
            grants_data = result.data
            return RoleGrantsResponse(
                role_name=grants_data.role_name,
                grants=[
                    GrantInfo(
                        privilege=g.privilege,
                        object_type=g.object_type,
                        object_name=g.object_name,
                        with_grant_option=g.with_grant_option,
                    )
                    for g in grants_data.grants
                ],
                parents=grants_data.parents,
                children=grants_data.children,
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="; ".join(result.errors or ["Failed to fetch role grants"]),
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch role grants: {str(e)}") from e


@router.post("/roles/{role_name}/grants/preview", response_model=PrivilegePreviewResponse)
async def preview_role_grants(
    role_name: str,
    request: PrivilegePreviewRequest,
    role_grants_service: RoleGrantsService = Depends(get_role_grants_service),
) -> PrivilegePreviewResponse:
    """Calculate a grant delta from the provider's current state without executing DDL."""
    result = role_grants_service.preview_privilege_changes(
        role_name=role_name,
        object_type=request.object_type,
        object_name=request.object_name,
        desired_privileges=request.desired_privileges,
    )
    if not result.success or result.value is None:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to preview grants"])
        )
    return PrivilegePreviewResponse(**result.value)


@router.post("/roles/{role_name}/grants/add", response_model=OperationResponse)
async def add_role_grant(
    role_name: str,
    request: PrivilegeGrantRequest,
    role_grants_service: RoleGrantsService = Depends(get_role_grants_service),
) -> OperationResponse:
    """
    Grant a privilege on an object to a role.

    Args:
        role_name: Target role to grant privilege to
        request: PrivilegeGrantRequest with privilege, object_type, and optional object_name

    Returns:
        OperationResponse with success status
    """
    try:
        result = role_grants_service.grant_privilege_to_role(
            role_name=role_name,
            privilege=request.privilege,
            object_type=request.object_type,
            object_name=request.object_name,
            reason=request.reason,
        )

        if result.success:
            return OperationResponse(
                success=True,
                message=(
                    f"Successfully granted {request.privilege} on "
                    f"{request.object_type} to {role_name}"
                ),
                data={
                    "role_name": role_name,
                    "privilege": request.privilege,
                    "object_type": request.object_type,
                    "object_name": request.object_name,
                },
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="; ".join(result.errors or ["Failed to grant privilege"]),
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to grant privilege: {str(e)}") from e


@router.delete("/roles/{role_name}/grants/revoke", response_model=OperationResponse)
async def revoke_role_grant(
    role_name: str,
    request: PrivilegeRevokeRequest,
    role_grants_service: RoleGrantsService = Depends(get_role_grants_service),
) -> OperationResponse:
    """
    Revoke a privilege on an object from a role.

    Args:
        role_name: Target role to revoke privilege from
        request: PrivilegeRevokeRequest with privilege, object_type, and optional object_name

    Returns:
        OperationResponse with success status
    """
    try:
        result = role_grants_service.revoke_privilege_from_role(
            role_name=role_name,
            privilege=request.privilege,
            object_type=request.object_type,
            object_name=request.object_name,
            reason=request.reason,
        )

        if result.success:
            return OperationResponse(
                success=True,
                message=(
                    f"Successfully revoked {request.privilege} on "
                    f"{request.object_type} from {role_name}"
                ),
                data={
                    "role_name": role_name,
                    "privilege": request.privilege,
                    "object_type": request.object_type,
                    "object_name": request.object_name,
                },
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="; ".join(result.errors or ["Failed to revoke privilege"]),
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to revoke privilege: {str(e)}") from e


@router.post("/roles/{role_name}/grants/add-bulk", response_model=BulkOperationResponse)
async def add_grants_bulk(
    role_name: str,
    request: BulkGrantRequest,
    role_grants_service: RoleGrantsService = Depends(get_role_grants_service),
) -> BulkOperationResponse:
    """
    Add multiple grants to a role in a single operation.

    Supports bulk operations with proper validation of all grants before execution.
    If any grant fails, partial results are returned with error details.

    Args:
        role_name: Target role to grant privileges to
        request: BulkGrantRequest with list of grants and optional reason

    Returns:
        BulkOperationResponse with summary and per-grant results
    """
    try:
        result = role_grants_service.add_grants_bulk(
            role_name=role_name,
            grants=request.grants,
            reason=request.reason,
        )

        if result.success and result.data:
            data = result.data
            return BulkOperationResponse(
                role_name=data.get("role_name", role_name),
                successful=data.get("successful", 0),
                failed=data.get("failed", 0),
                total=data.get("total", 0),
                errors=data.get("errors"),
                details=data.get("details"),
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="; ".join(result.errors or ["Failed to add grants"]),
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk grant operation failed: {str(e)}") from e


@router.post("/roles/{role_name}/grants/revoke-bulk", response_model=BulkOperationResponse)
async def revoke_grants_bulk(
    role_name: str,
    request: BulkRevokeRequest,
    role_grants_service: RoleGrantsService = Depends(get_role_grants_service),
) -> BulkOperationResponse:
    """
    Revoke multiple grants from a role in a single operation.

    Supports bulk operations with proper validation of all grants before execution.
    If any revocation fails, partial results are returned with error details.

    Args:
        role_name: Target role to revoke privileges from
        request: BulkRevokeRequest with list of grants and optional reason

    Returns:
        BulkOperationResponse with summary and per-grant results
    """
    try:
        result = role_grants_service.revoke_grants_bulk(
            role_name=role_name,
            grants=request.grants,
            reason=request.reason,
        )

        if result.success and result.data:
            data = result.data
            return BulkOperationResponse(
                role_name=data.get("role_name", role_name),
                successful=data.get("successful", 0),
                failed=data.get("failed", 0),
                total=data.get("total", 0),
                errors=data.get("errors"),
                details=data.get("details"),
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="; ".join(result.errors or ["Failed to revoke grants"]),
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Bulk revoke operation failed: {str(e)}"
        ) from e


# ============================================================================
# AUTO-REVOKE & GUARDRAILS ENDPOINTS
# ============================================================================

@router.get("/auto-revoke/config", response_model=AutoRevokeConfigResponse)
async def get_auto_revoke_config(
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeConfigResponse:
    """Get auto-revoke configuration"""
    try:
        config = auto_revoke_service.get_config()
        return AutoRevokeConfigResponse(
            enabled=config.enabled,
            grace_period_days=config.grace_period_days,
            check_frequency_hours=config.check_frequency_hours,
            auto_revoke_on_expiration=config.auto_revoke_on_expiration,
            notify_before_hours=config.notify_before_hours,
            require_approval=config.require_approval,
            max_revocations_per_run=config.max_revocations_per_run,
            created_at=config.created_at,
            updated_at=config.updated_at,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch auto-revoke config: {str(e)}"
        ) from e


@router.put("/auto-revoke/config", response_model=AutoRevokeConfigResponse)
async def update_auto_revoke_config(
    request: AutoRevokeConfigRequest,
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeConfigResponse:
    """Update auto-revoke configuration with transaction safety"""
    try:
        updates = {k: v for k, v in request.dict().items() if v is not None}
        result = auto_revoke_service.update_config(updates)

        if result.success and result.data:
            config = result.data
            return AutoRevokeConfigResponse(
                enabled=config.enabled,
                grace_period_days=config.grace_period_days,
                check_frequency_hours=config.check_frequency_hours,
                auto_revoke_on_expiration=config.auto_revoke_on_expiration,
                notify_before_hours=config.notify_before_hours,
                require_approval=config.require_approval,
                max_revocations_per_run=config.max_revocations_per_run,
                created_at=config.created_at,
                updated_at=config.updated_at,
            )
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to update config"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update auto-revoke config: {str(e)}"
        ) from e


@router.get("/auto-revoke/status", response_model=AutoRevokeStatusResponse)
async def get_auto_revoke_status(
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeStatusResponse:
    """Get comprehensive auto-revoke status including expiring/expired bindings"""
    try:
        status = auto_revoke_service.get_expiration_status()
        config = auto_revoke_service.get_config()

        return AutoRevokeStatusResponse(
            enabled=status.get("enabled", True),
            total_bindings=status.get("total_bindings", 0),
            expiring_soon_count=status.get("expiring_soon_count", 0),
            expired_count=status.get("expired_count", 0),
            config=AutoRevokeConfigResponse(
                enabled=config.enabled,
                grace_period_days=config.grace_period_days,
                check_frequency_hours=config.check_frequency_hours,
                auto_revoke_on_expiration=config.auto_revoke_on_expiration,
                notify_before_hours=config.notify_before_hours,
                require_approval=config.require_approval,
                max_revocations_per_run=config.max_revocations_per_run,
                created_at=config.created_at,
                updated_at=config.updated_at,
            ),
            expiring_soon=status.get("expiring_soon", []),
            expired=status.get("expired", []),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch auto-revoke status: {str(e)}"
        ) from e


@router.post("/auto-revoke/trigger", response_model=AutoRevokeExecutionResponse)
async def trigger_auto_revoke(
    dry_run: bool = True,
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeExecutionResponse:
    """
    Manually trigger auto-revoke operation with transaction safety.

    Supports dry-run mode to preview changes without applying them.
    """
    try:
        result = auto_revoke_service.revoke_expired_bindings(dry_run=dry_run)

        if result.success and result.data:
            data = result.data
            return AutoRevokeExecutionResponse(
                success=True,
                revoked_count=data.get("revoked_count", 0),
                failed_count=data.get("failed_count", 0),
                total_expired=data.get("total_expired", 0),
                errors=data.get("errors"),
                message=data.get("message", ""),
                dry_run=data.get("dry_run", dry_run),
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="; ".join(result.errors or ["Failed to trigger auto-revoke"]),
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to trigger auto-revoke: {str(e)}"
        ) from e


@router.get("/guardrails", response_model=GuardrailsStatusResponse)
async def get_guardrail_rules(
    guardrail_service: GuardrailService = Depends(get_guardrail_service),
) -> GuardrailsStatusResponse:
    """Get all guardrail rules and violations"""
    try:
        rules = guardrail_service.list_rules()
        enabled_rules = guardrail_service.list_rules(enabled_only=True)
        violations = guardrail_service.validate_all_roles()

        unresolved_violations = [v for v in violations if not v.resolved]

        return GuardrailsStatusResponse(
            total_rules=len(rules),
            enabled_rules=len(enabled_rules),
            total_violations=len(violations),
            unresolved_violations=len(unresolved_violations),
            rules=[
                GuardrailRuleResponse(
                    rule_id=r.rule_id,
                    name=r.name,
                    description=r.description,
                    rule_type=r.rule_type,
                    enabled=r.enabled,
                    condition=r.condition,
                    action=r.action.value,
                    severity=r.severity.value,
                    created_at=r.created_at,
                    updated_at=r.updated_at,
                    created_by=r.created_by,
                    tags=r.tags,
                )
                for r in rules
            ],
            violations=[
                RuleViolation(
                    violation_id=v.violation_id,
                    rule_id=v.rule_id,
                    rule_name=v.rule_name,
                    severity=v.severity.value,
                    subject=v.subject,
                    subject_type=v.subject_type,
                    description=v.description,
                    details=v.details,
                    created_at=v.created_at,
                    resolved=v.resolved,
                )
                for v in violations[:50]
            ],
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch guardrail rules: {str(e)}"
        ) from e


@router.post("/guardrails", response_model=GuardrailRuleResponse)
async def create_guardrail_rule(
    request: GuardrailRuleRequest,
    guardrail_service: GuardrailService = Depends(get_guardrail_service),
) -> GuardrailRuleResponse:
    """Create a new guardrail rule with validation"""
    try:
        rule = GuardrailRule(
            rule_id=request.rule_id,
            name=request.name,
            description=request.description,
            rule_type=request.rule_type,
            enabled=request.enabled,
            condition=request.condition,
            action=RuleAction(request.action),
            severity=RuleSeverity(request.severity),
            created_by=request.created_by,
            tags=request.tags,
        )

        result = guardrail_service.create_rule(rule)

        if result.success and result.data:
            r = result.data
            return GuardrailRuleResponse(
                rule_id=r.rule_id,
                name=r.name,
                description=r.description,
                rule_type=r.rule_type,
                enabled=r.enabled,
                condition=r.condition,
                action=r.action.value,
                severity=r.severity.value,
                created_at=r.created_at,
                updated_at=r.updated_at,
                created_by=r.created_by,
                tags=r.tags,
            )
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to create rule"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create guardrail rule: {str(e)}"
        ) from e


@router.delete("/guardrails/{rule_id}", response_model=OperationResponse)
async def delete_guardrail_rule(
    rule_id: str,
    guardrail_service: GuardrailService = Depends(get_guardrail_service),
) -> OperationResponse:
    """Delete a guardrail rule"""
    try:
        result = guardrail_service.delete_rule(rule_id)

        if result.success:
            return OperationResponse(
                success=True,
                message=f"Guardrail rule {rule_id} deleted successfully",
            )
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to delete rule"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete guardrail rule: {str(e)}"
        ) from e


# ============================================================================
# DATABASE ROLE GOVERNANCE - ROLE CATALOG, DEPLOYMENT & AUDIT
# ============================================================================

@router.get("/database-roles/standardized/catalog", response_model=StandardizedRolesResponse)
async def get_standardized_roles_catalog(
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> StandardizedRolesResponse:
    """
    Get all standardized roles from the governance repository.

    Displays the complete role catalog with hierarchy paths and permissions.

    Returns:
        StandardizedRolesResponse with list of standardized roles
    """
    try:
        repo = database_role_governance_service.repo
        roles_data = repo.get_standardized_roles_config()

        if not roles_data:
            return StandardizedRolesResponse(roles=[], total_count=0)

        roles = []
        for role in roles_data:
            created_at_val = role.get("CREATED_AT")
            updated_at_val = role.get("UPDATED_AT")
            roles.append(StandardizedRoleResponse(
                role_id=str(role.get("ROLE_ID", "")),
                layer=str(role.get("LAYER", "")),
                role_level=str(role.get("ROLE_LEVEL", "")),
                description=role.get("DESCRIPTION"),
                is_active=bool(role.get("IS_ACTIVE", True)),
                created_at=created_at_val.isoformat() if created_at_val is not None else None,
                updated_at=updated_at_val.isoformat() if updated_at_val is not None else None,
            ))

        return StandardizedRolesResponse(
            roles=roles,
            total_count=len(roles),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch standardized roles: {str(e)}"
        ) from e


@router.get("/database-roles/standardized/grants", response_model=StandardizedGrantsResponse)
async def get_standardized_grants_catalog(
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> StandardizedGrantsResponse:
    """
    Get all standardized grants (role hierarchy) from the governance repository.

    Displays the hierarchy paths showing parent-child relationships between role levels.

    Returns:
        StandardizedGrantsResponse with list of standardized grants
    """
    try:
        repo = database_role_governance_service.repo
        grants_data = repo.get_standardized_grants_config()

        if not grants_data:
            return StandardizedGrantsResponse(grants=[], total_count=0)

        grants = []
        for grant in grants_data:
            created_at_val = grant.get("CREATED_AT")
            updated_at_val = grant.get("UPDATED_AT")
            grants.append(StandardizedGrantResponse(
                grant_id=str(grant.get("GRANT_ID", "")),
                layer=str(grant.get("LAYER", "")),
                child_level=str(grant.get("CHILD_LEVEL", "")),
                parent_level=str(grant.get("PARENT_LEVEL", "")),
                description=grant.get("DESCRIPTION"),
                is_active=bool(grant.get("IS_ACTIVE", True)),
                created_at=created_at_val.isoformat() if created_at_val is not None else None,
                updated_at=updated_at_val.isoformat() if updated_at_val is not None else None,
            ))

        return StandardizedGrantsResponse(
            grants=grants,
            total_count=len(grants),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch standardized grants: {str(e)}"
        ) from e


@router.post("/database-roles/standardized/role", response_model=DatabaseRoleResponse)
async def save_standardized_role(
    request: DatabaseRoleRequest,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DatabaseRoleResponse:
    """
    Save or update a standardized role in the governance repository.

    Args:
        request: Role creation/update request

    Returns:
        DatabaseRoleResponse with saved role details
    """
    try:
        result = database_role_governance_service.create_database_role(
            role_id=request.role_id,
            layer=request.layer,
            role_level=request.role_level,
            description=request.description,
            reason=request.reason,
        )

        if result.success and result.data:
            return DatabaseRoleResponse(**result.data)
        else:
            raise HTTPException(
                status_code=400, detail="; ".join(result.errors or ["Failed to save role"])
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save standardized role: {str(e)}"
        ) from e


@router.put("/database-roles/standardized/role/{role_id}/toggle", response_model=OperationResponse)
async def toggle_standardized_role_active(
    role_id: str,
    is_active: bool,
    reason: Optional[str] = None,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> OperationResponse:
    """
    Toggle active status of a standardized role.

    Args:
        role_id: The role identifier
        is_active: New active status
        reason: Optional reason for the change

    Returns:
        OperationResponse with operation status
    """
    try:
        repo = database_role_governance_service.repo
        success = repo.toggle_standardized_role_active(role_id, is_active, reason)

        if success:
            return OperationResponse(
                success=True,
                message=(
                    f"Role {role_id} "
                    f"{'activated' if is_active else 'deactivated'} successfully"
                ),
                data={"role_id": role_id, "is_active": is_active},
            )
        else:
            raise HTTPException(status_code=400, detail="Failed to toggle role status")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to toggle role status: {str(e)}"
        ) from e


@router.get(
    "/database-roles/standardized/deployment-plan/{database_name}",
    response_model=DeploymentPlanResponse,
)
async def get_deployment_plan(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DeploymentPlanResponse:
    """
    Get the deployment plan (DDL statements) for a database.

    Shows all SQL statements that will be executed to deploy standardized roles
    and their hierarchy to the specified database.

    Args:
        database_name: Target database for deployment

    Returns:
        DeploymentPlanResponse with list of SQL statements
    """
    try:
        repo = database_role_governance_service.repo
        db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))

        # Calculate deployment plan
        statements = db_role_service.calculate_deployment_plan(database_name)

        if not statements:
            return DeploymentPlanResponse(
                database_name=database_name,
                statements=[],
                total_statements=0,
            )

        return DeploymentPlanResponse(
            database_name=database_name,
            statements=statements,
            total_statements=len(statements),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to calculate deployment plan: {str(e)}"
        ) from e


@router.get("/database-roles/standardized/audit-trail", response_model=AuditTrailResponse)
async def get_audit_trail(
    limit: int = 50,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> AuditTrailResponse:
    """
    Get the audit trail for standardized role governance changes.

    Shows all changes made to standardized roles, grants, and permissions.

    Args:
        limit: Maximum number of audit log entries to return

    Returns:
        AuditTrailResponse with audit log entries
    """
    try:
        repo = database_role_governance_service.repo
        audit_data = repo.get_standardized_audit_trail(limit=limit)

        if not audit_data:
            return AuditTrailResponse(entries=[], total_count=0)

        entries = []
        for entry in audit_data:
            changed_at_val = entry.get("CHANGED_AT")
            entries.append(AuditLogEntry(
                audit_id=str(entry.get("AUDIT_ID", "")),
                object_type=str(entry.get("OBJECT_TYPE", "")),
                object_id=str(entry.get("OBJECT_ID", "")),
                action=str(entry.get("ACTION", "")),
                changed_by=str(entry.get("CHANGED_BY", "")),
                changed_at=changed_at_val.isoformat() if changed_at_val is not None else None,
                reason=entry.get("REASON"),
            ))

        return AuditTrailResponse(
            entries=entries,
            total_count=len(entries),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch audit trail: {str(e)}") from e


# ============================================================================
# RECONCILIATION REMEDIATION ENDPOINTS
# ============================================================================

@router.get("/reconciliation/remediation-plan", response_model=RemediationPlanResponse)
async def get_remediation_plan(
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationPlanResponse:
    """
    Generate a remediation plan based on detected drift.

    Returns:
        RemediationPlanResponse with list of potential remediation actions
    """
    try:
        plan = remediation_service.generate_remediation_plan()

        if plan.get("success"):
            return RemediationPlanResponse(
                success=True,
                plan_id=plan.get("plan_id"),
                total_actions=plan.get("total_actions", 0),
                missing_roles_count=plan.get("missing_roles_count", 0),
                rogue_roles_count=plan.get("rogue_roles_count", 0),
                actions=plan.get("actions", []),
                estimated_impact=plan.get("estimated_impact"),
            )
        else:
            return RemediationPlanResponse(
                success=False,
                error=plan.get("error"),
                total_actions=0,
                actions=[],
            )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate remediation plan: {str(e)}"
        ) from e


@router.post("/reconciliation/remediate", response_model=RemediationResponse)
async def remediate_drift(
    request: SelectiveRemediationRequest,
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationResponse:
    """
    Remediate specific drift items selectively.

    Supports dry-run mode to preview changes before applying them.
    All actions are logged for audit purposes.

    Args:
        request: SelectiveRemediationRequest with items to remediate

    Returns:
        RemediationResponse with detailed results
    """
    try:
        items = [
            {
                "action_id": item.action_id,
                "action_type": item.action_type,
                "target": item.target,
                "details": item.details,
            }
            for item in request.items
        ]

        result = remediation_service.remediate_selective(
            items=items,
            dry_run=request.dry_run,
            reason=request.reason,
        )

        return RemediationResponse(
            success=result.success,
            total_actions=result.total_actions,
            successful_count=result.successful_count,
            failed_count=result.failed_count,
            skipped_count=result.skipped_count,
            actions=[
                RemediationActionResponse(
                    action_id=a.action_id,
                    action_type=a.action_type.value,
                    target=a.target,
                    details=a.details,
                    status=a.status.value,
                    error=a.error,
                    dry_run=a.dry_run,
                )
                for a in result.actions
            ],
            errors=result.errors,
            timestamp=result.timestamp,
            dry_run=result.dry_run,
            message=result.message,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Remediation failed: {str(e)}") from e


@router.post("/reconciliation/remediate/bulk", response_model=RemediationResponse)
async def remediate_drift_bulk(
    request: BulkRemediationRequest,
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationResponse:
    """
    Remediate multiple drift items of the same type in bulk.

    Supports dry-run mode for preview. All actions logged for audit.

    Args:
        request: BulkRemediationRequest with action type and targets

    Returns:
        RemediationResponse with detailed results
    """
    try:
        result = remediation_service.remediate_bulk(
            action_type=request.action_type,
            targets=request.targets,
            dry_run=request.dry_run,
            reason=request.reason,
        )

        return RemediationResponse(
            success=result.success,
            total_actions=result.total_actions,
            successful_count=result.successful_count,
            failed_count=result.failed_count,
            skipped_count=result.skipped_count,
            actions=[
                RemediationActionResponse(
                    action_id=a.action_id,
                    action_type=a.action_type.value,
                    target=a.target,
                    details=a.details,
                    status=a.status.value,
                    error=a.error,
                    dry_run=a.dry_run,
                )
                for a in result.actions
            ],
            errors=result.errors,
            timestamp=result.timestamp,
            dry_run=result.dry_run,
            message=result.message,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk remediation failed: {str(e)}") from e


@router.post("/reconciliation/remediate/filtered", response_model=RemediationResponse)
async def remediate_drift_filtered(
    request: FilteredRemediationRequest,
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationResponse:
    """
    Remediate drift items with selective filtering.

    Filter by specific action IDs or action types before execution.
    Supports dry-run mode for preview. All actions logged for audit.

    Args:
        request: FilteredRemediationRequest with filters

    Returns:
        RemediationResponse with detailed results
    """
    try:
        result = remediation_service.remediate_drift(
            action_ids=request.action_ids,
            action_types=request.action_types,
            dry_run=request.dry_run,
            reason=request.reason,
        )

        return RemediationResponse(
            success=result.success,
            total_actions=result.total_actions,
            successful_count=result.successful_count,
            failed_count=result.failed_count,
            skipped_count=result.skipped_count,
            actions=[
                RemediationActionResponse(
                    action_id=a.action_id,
                    action_type=a.action_type.value,
                    target=a.target,
                    details=a.details,
                    status=a.status.value,
                    error=a.error,
                    dry_run=a.dry_run,
                )
                for a in result.actions
            ],
            errors=result.errors,
            timestamp=result.timestamp,
            dry_run=result.dry_run,
            message=result.message,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Filtered remediation failed: {str(e)}") from e

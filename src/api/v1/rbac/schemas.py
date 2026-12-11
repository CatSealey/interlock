"""Pydantic request/response schemas for the RBAC API.

Extracted from rbac.py, which had grown past a maintainable size. The
endpoint modules import from here so no schema is defined twice.
"""


from typing import Dict, Any, List, Optional, Protocol
from pydantic import BaseModel

class HierarchyServiceProtocol(Protocol):
    """Minimum hierarchy capability required by reconciliation endpoints."""

    def build_hierarchy_tree(self, rbac_source: str) -> List[Any]:
        """Build a hierarchy tree for the specified RBAC source."""
        raise NotImplementedError


class RoleDetailsServiceProtocol(Protocol):
    """Minimum role capability required by role-details endpoints."""

    def get_role(self, role_name: str) -> Any:
        """Return the role definition for the specified role name."""
        raise NotImplementedError
    def get_role_bindings(self, role_name: str) -> Any:
        """Return the role bindings for the specified role name."""
        raise NotImplementedError


class RoleGrantsServiceProtocol(Protocol):
    """Minimum grant capability required by role-details endpoints."""

    def get_role_grants(self, role_name: str, /) -> Any:
        """Return the role grants for the specified role name."""
        raise NotImplementedError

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


class SchemasResponse(BaseModel):
    """Response listing schemas within a database"""
    schemas: List[str]
    total_count: int


class TablesResponse(BaseModel):
    """Response listing tables within a database schema"""
    tables: List[str]
    total_count: int


class ColumnsResponse(BaseModel):
    """Response listing columns within a table"""
    columns: List[str]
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
    present: Optional[int] = None
    total: Optional[int] = None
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


class BulkDatabaseStatusRequest(BaseModel):
    """Request to compute status rows for many databases in one call"""
    database_names: List[str]


class DeployResponse(BaseModel):
    """Response for deployment operation"""
    success: bool
    database_name: str
    statements_executed: int
    failed_statements: int
    message: str
    errors: Optional[List[str]] = None


class AccountRoleMappingResponse(BaseModel):
    """A standardized role level -> account role mapping"""
    mapping_id: str
    role_id: str
    account_role_name: str
    is_active: bool = True


class AccountRoleMappingsResponse(BaseModel):
    """Response listing account role mappings"""
    mappings: List[AccountRoleMappingResponse]
    total_count: int


class AccountRoleMappingRequest(BaseModel):
    """Request to map a standardized role level to an account role"""
    role_id: str
    account_role_name: str


class DatabaseRoleNamesResponse(BaseModel):
    """Response listing the database roles actually deployed in a database"""
    roles: List[str]
    total_count: int


class GrantDatabaseRoleRequest(BaseModel):
    """Request to grant a deployed database role to an account role"""
    role_name: str
    account_role_name: str


class GrantDatabaseRoleResponse(BaseModel):
    """Response for granting a database role to an account role"""
    success: bool
    database_name: str
    role_name: str
    account_role_name: str
    sql: str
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
    planned_revocations: Optional[List[Dict[str, str]]] = None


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

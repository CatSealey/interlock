"""Database-role catalog, deployment and audit.

Split out of rbac.py; the router here is included by it, so paths and
registration order are unchanged.
"""


from typing import Optional
from fastapi import APIRouter, HTTPException, Depends

from src.domain.rbac.database_role_governance_service import DatabaseRoleGovernanceService
from src.domain.rbac.database_role_service import DatabaseRoleServiceImpl
from src.api.dependencies import (
    get_database_role_governance_service,
)
from src.api.v1.rbac.schemas import (
    AccountRoleMappingRequest,
    AccountRoleMappingResponse,
    AccountRoleMappingsResponse,
    AuditLogEntry,
    AuditTrailResponse,
    DatabaseRoleRequest,
    DatabaseRoleResponse,
    DeploymentPlanResponse,
    OperationResponse,
    StandardizedGrantResponse,
    StandardizedGrantsResponse,
    StandardizedRoleResponse,
    StandardizedRolesResponse,
)

router = APIRouter(tags=["rbac"])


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


@router.delete("/database-roles/standardized/role/{role_id}", response_model=OperationResponse)
async def delete_standardized_role(
    role_id: str,
    reason: Optional[str] = None,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> OperationResponse:
    """
    Delete a standardized role from the governance repository.

    Args:
        role_id: The role identifier to delete
        reason: Optional reason for the deletion

    Returns:
        OperationResponse with operation status
    """
    repo = database_role_governance_service.repo
    success = repo.delete_standardized_role(role_id, reason)

    if success:
        return OperationResponse(
            success=True,
            message=f"Role {role_id} deleted successfully",
            data={"role_id": role_id},
        )
    else:
        raise HTTPException(status_code=400, detail="Failed to delete role")


@router.get(
    "/database-roles/standardized/account-role-mappings",
    response_model=AccountRoleMappingsResponse,
)
async def get_account_role_mappings(
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> AccountRoleMappingsResponse:
    """
    Get the account-role mappings configured for standardized role levels.

    These are applied to every managed database on deploy: each database's
    deployed instance of ROLE_ID (e.g. TEST_DB__SCH_WRITER) is granted to the
    mapped account role, instead of granting it database-by-database.

    Returns:
        AccountRoleMappingsResponse with list of mappings
    """
    result = database_role_governance_service.get_account_role_mappings()

    if not result.success or result.data is None:
        raise HTTPException(
            status_code=500, detail="; ".join(result.errors or ["Unknown error"]))

    mappings = [
        AccountRoleMappingResponse(
            mapping_id=str(row.get("MAPPING_ID", "")),
            role_id=str(row.get("ROLE_ID", "")),
            account_role_name=str(row.get("ACCOUNT_ROLE_NAME", "")),
            is_active=bool(row.get("IS_ACTIVE", True)),
        )
        for row in result.data
    ]

    return AccountRoleMappingsResponse(mappings=mappings, total_count=len(mappings))


@router.post(
    "/database-roles/standardized/account-role-mapping",
    response_model=AccountRoleMappingResponse,
)
async def create_account_role_mapping(
    request: AccountRoleMappingRequest,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> AccountRoleMappingResponse:
    """
    Map a standardized role level to an account role.

    Args:
        request: The role level and the account role to map it to

    Returns:
        AccountRoleMappingResponse with the created mapping
    """
    result = database_role_governance_service.create_account_role_mapping(
        role_id=request.role_id,
        account_role_name=request.account_role_name,
    )

    if result.success and result.data:
        return AccountRoleMappingResponse(
            mapping_id=str(result.data.get("mapping_id", "")),
            role_id=request.role_id,
            account_role_name=request.account_role_name,
            is_active=True,
        )
    else:
        raise HTTPException(
            status_code=400,
            detail="; ".join(result.errors or ["Failed to save account role mapping"]),
        )


@router.delete(
    "/database-roles/standardized/account-role-mapping/{mapping_id}",
    response_model=OperationResponse,
)
async def delete_account_role_mapping(
    mapping_id: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> OperationResponse:
    """
    Remove a standardized role level -> account role mapping.

    Args:
        mapping_id: The mapping identifier to delete

    Returns:
        OperationResponse with operation status
    """
    result = database_role_governance_service.delete_account_role_mapping(mapping_id)

    if result.success:
        return OperationResponse(
            success=True,
            message=f"Mapping {mapping_id} deleted successfully",
            data={"mapping_id": mapping_id},
        )
    else:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to delete mapping"]))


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

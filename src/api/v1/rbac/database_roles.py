"""Database-role governance: managed databases, role CRUD, permissions.

Split out of rbac.py; the router here is included by it, so paths and
registration order are unchanged.
"""


from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends

from src.domain.rbac.database_role_governance_service import DatabaseRoleGovernanceService
from src.api.dependencies import (
    get_database_role_governance_service,
)
from src.api.v1.rbac.schemas import (
    AvailablePrivilegesResponse,
    ColumnsResponse,
    DatabaseManagementRequest,
    DatabaseManagementResponse,
    DatabaseRoleRequest,
    DatabaseRoleResponse,
    DatabaseRolesResponse,
    ManagedDatabase,
    ManagedDatabasesResponse,
    OperationResponse,
    RolePermissionRequest,
    RolePermissionResponse,
    SchemasResponse,
    TablesResponse,
    UnmanagedDatabasesResponse,
)

router = APIRouter(tags=["rbac"])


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
    result = database_role_governance_service.update_managed_database(
        database_name=request.database_name,
        is_managed=request.is_managed,
    )

    if result.success and result.data:
        return DatabaseManagementResponse(**result.data)
    else:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to update database"]))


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


@router.get("/databases/{database_name}/schemas", response_model=SchemasResponse)
async def get_schemas(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> SchemasResponse:
    """
    Get all schemas within a database.

    Returns:
        SchemasResponse with list of schema names
    """
    result = database_role_governance_service.get_schemas(database_name)

    if result.success and result.data is not None:
        return SchemasResponse(schemas=result.data, total_count=len(result.data))
    else:
        raise HTTPException(
            status_code=500, detail="; ".join(result.errors or ["Unknown error"]))


@router.get("/databases/{database_name}/schemas/{schema_name}/tables", response_model=TablesResponse)
async def get_tables(
    database_name: str,
    schema_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> TablesResponse:
    """
    Get all tables within a database schema.

    Returns:
        TablesResponse with list of table names
    """
    result = database_role_governance_service.get_tables(database_name, schema_name)

    if result.success and result.data is not None:
        return TablesResponse(tables=result.data, total_count=len(result.data))
    else:
        raise HTTPException(
            status_code=500, detail="; ".join(result.errors or ["Unknown error"]))


@router.get(
    "/databases/{database_name}/schemas/{schema_name}/tables/{table_name}/columns",
    response_model=ColumnsResponse,
)
async def get_columns(
    database_name: str,
    schema_name: str,
    table_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService = Depends(
        get_database_role_governance_service),
) -> ColumnsResponse:
    """
    Get all columns within a table.

    Returns:
        ColumnsResponse with list of column names
    """
    result = database_role_governance_service.get_columns(database_name, schema_name, table_name)

    if result.success and result.data is not None:
        return ColumnsResponse(columns=result.data, total_count=len(result.data))
    else:
        raise HTTPException(
            status_code=500, detail="; ".join(result.errors or ["Unknown error"]))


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
    result = database_role_governance_service.get_role_permissions(role_id)

    if result.success and result.data is not None:
        return result.data
    else:
        raise HTTPException(
            status_code=500, detail="; ".join(result.errors or ["Failed to fetch permissions"])
        )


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

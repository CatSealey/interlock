"""Database discovery endpoints.

Split out of rbac.py; the router here is included by it, so paths and
registration order are unchanged.
"""


from fastapi import APIRouter, Depends, HTTPException

from src.api.dependencies import (
    get_database_role_governance_service,
)
from src.api.v1.rbac.schemas import (
    BulkDatabaseStatusRequest,
    DatabaseDiscoveryResponse,
    DatabaseRoleNamesResponse,
    DatabaseRoleStatusRow,
    DeployResponse,
    GrantCount,
    GrantDatabaseRoleRequest,
    GrantDatabaseRoleResponse,
    OffboardResponse,
    PermissionCounts,
    RoleCount,
    StandardizeResponse,
)
from src.domain.rbac.database_role_governance_service import (
    DatabaseRoleGovernanceService,
)
from src.domain.rbac.database_role_service import DatabaseRoleServiceImpl
from src.domain.rbac.standard_model import (
    STANDARD_DATABASE_GRANTS,
    STANDARD_PERMISSIONS,
    STANDARD_SCHEMA_GRANTS,
)

router = APIRouter(tags=["rbac"])


# ============================================================================

def _build_status_row(
    database_name: str, status_info: dict, perm_counts: dict,
) -> DatabaseRoleStatusRow:
    """Turn a raw status dict (as computed by DatabaseRoleServiceImpl) into an API row.

    Pulled out of the single-database endpoint so the bulk endpoint below can
    reuse the exact same mapping without duplicating it per database.
    """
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

    # Count grants (fallback to canonical standard totals if config-derived map is empty)
    db_grants_exist = status_info.get('db_grants_exist', {})
    db_grants_present = sum(1 for value in db_grants_exist.values() if value)
    db_grants_total = len(db_grants_exist) or len(STANDARD_DATABASE_GRANTS)

    schema_grants_exist = status_info.get('schema_grants_exist', {})
    schema_grants_present = sum(1 for value in schema_grants_exist.values() if value)
    schema_grants_total = len(schema_grants_exist) or len(STANDARD_SCHEMA_GRANTS)

    # Permission totals come from configuration with canonical fallback.
    db_perms_count = perm_counts.get('db_total', 0)
    schema_perms_count = perm_counts.get('schema_total', 0)
    if not db_perms_count:
        db_perms_count = sum(
            1 for permission in STANDARD_PERMISSIONS if permission[0] == 'DATABASE')
    if not schema_perms_count:
        schema_perms_count = sum(
            1 for permission in STANDARD_PERMISSIONS if permission[0] == 'SCHEMA')

    # Use privilege verification counts when available; fallback to legacy booleans.
    db_priv_total_from_status = status_info.get('db_privileges_total')
    if db_priv_total_from_status:
        db_perms_count = db_priv_total_from_status
    db_perms_present = status_info.get('db_privileges_present')
    if db_perms_present is None:
        db_perms_present = db_perms_count if status_info.get('db_privileges_granted') else 0

    schema_priv_total_from_status = status_info.get('schema_privileges_total')
    if schema_priv_total_from_status:
        schema_perms_count = schema_priv_total_from_status
    schema_perms_present = status_info.get('schema_privileges_present')
    if schema_perms_present is None:
        schema_perms_present = (
            schema_perms_count if status_info.get('schema_privileges_granted') else 0
        )

    # Determine individual status icons
    db_roles_status = (
        '✓' if db_roles_present == db_roles_total and db_roles_total > 0
        else ('⚠️' if db_roles_present > 0 else '❌')
    )
    db_grants_status = (
        '✓' if db_grants_present == db_grants_total and db_grants_total > 0
        else ('⚠️' if db_grants_present > 0 else '❌')
    )
    db_perms_status = '✓' if db_perms_present == db_perms_count and db_perms_count > 0 else '❌'

    schema_roles_status = (
        '✓' if schema_roles_present == schema_roles_total and schema_roles_total > 0
        else ('⚠️' if schema_roles_present > 0 else '❌')
    )
    schema_grants_status = (
        '✓' if schema_grants_present == schema_grants_total and schema_grants_total > 0
        else ('⚠️' if schema_grants_present > 0 else '❌')
    )
    schema_perms_status = (
        '✓'
        if schema_perms_present == schema_perms_count and schema_perms_count > 0
        else '❌'
    )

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
            present=db_grants_present,
            total=db_grants_total,
            status=db_grants_status,
        ),
        db_permissions=GrantCount(
            count=db_perms_present,
            present=db_perms_present,
            total=db_perms_count,
            status=db_perms_status,
        ),
        schema_roles=RoleCount(
            present=schema_roles_present,
            total=schema_roles_total,
            status=schema_roles_status,
        ),
        schema_grants=GrantCount(
            count=schema_grants_present,
            present=schema_grants_present,
            total=schema_grants_total,
            status=schema_grants_status,
        ),
        schema_permissions=GrantCount(
            count=schema_perms_present,
            present=schema_perms_present,
            total=schema_perms_count,
            status=schema_perms_status,
        ),
        non_standard_roles_count=len(status_info.get('non_standard_roles', [])),
    )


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
    # Access the repository through the service
    repo = database_role_governance_service.repo
    counts = repo.get_permission_counts()

    return PermissionCounts(
        db_roles_with_perms=counts.get('db_roles_with_perms', 0),
        schema_roles_with_perms=counts.get('schema_roles_with_perms', 0),
        db_total=counts.get('db_total', 0),
        schema_total=counts.get('schema_total', 0),
    )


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
    repo = database_role_governance_service.repo
    db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))

    # Get detailed status
    status_info = db_role_service.get_database_role_status(database_name)

    if not status_info:
        raise HTTPException(status_code=404, detail=f"Database {database_name} not found")

    return _build_status_row(database_name, status_info, repo.get_permission_counts())


@router.post("/database-roles/status/bulk", response_model=DatabaseDiscoveryResponse)
async def get_database_role_status_bulk(
    request: BulkDatabaseStatusRequest,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DatabaseDiscoveryResponse:
    """
    Get status for many databases in a single round trip.

    The Discovery table previously issued one request per visible database;
    for accounts with many databases that meant one HTTP round trip (and the
    Snowflake calls behind it) per row. This computes every row against one
    shared service instance and one permission-count lookup instead.

    Args:
        request: The database names to check

    Returns:
        DatabaseDiscoveryResponse with one row per requested database
    """
    repo = database_role_governance_service.repo
    db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))
    perm_counts = repo.get_permission_counts()

    rows = []
    for database_name in request.database_names:
        status_info = db_role_service.get_database_role_status(database_name)
        if not status_info:
            continue
        rows.append(_build_status_row(database_name, status_info, perm_counts))

    return DatabaseDiscoveryResponse(
        databases=rows,
        permission_counts=PermissionCounts(
            db_roles_with_perms=perm_counts.get('db_roles_with_perms', 0),
            schema_roles_with_perms=perm_counts.get('schema_roles_with_perms', 0),
            db_total=perm_counts.get('db_total', 0),
            schema_total=perm_counts.get('schema_total', 0),
        ),
        total_count=len(rows),
    )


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
    success, statements_executed, errors = (
        db_role_service.deploy_database_governance_detailed(database_name))

    if success:
        return DeployResponse(
            success=True,
            database_name=database_name,
            statements_executed=statements_executed,
            failed_statements=0,
            message=f"Successfully deployed {statements_executed} statements to {database_name}",
        )
    else:
        return DeployResponse(
            success=False,
            database_name=database_name,
            statements_executed=statements_executed,
            failed_statements=len(errors),
            message=f"Deployment to {database_name} completed with errors",
            errors=errors,
        )


@router.get("/database-roles/{database_name}/roles", response_model=DatabaseRoleNamesResponse)
async def get_database_role_names(
    database_name: str,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> DatabaseRoleNamesResponse:
    """
    List the database roles actually deployed in a database.

    Used to populate a "grant to account role" picker with real, deployed
    roles rather than guessed names.

    Args:
        database_name: Name of the database to inspect

    Returns:
        DatabaseRoleNamesResponse with the deployed role names
    """
    repo = database_role_governance_service.repo
    gateway = getattr(repo, "gateway", None)
    if gateway is None:
        raise HTTPException(status_code=500, detail="No provider gateway available")

    roles = gateway.list_database_roles(database_name)
    return DatabaseRoleNamesResponse(roles=roles, total_count=len(roles))


@router.post(
    "/database-roles/{database_name}/grant-to-account-role",
    response_model=GrantDatabaseRoleResponse,
)
async def grant_database_role_to_account_role(
    database_name: str,
    request: GrantDatabaseRoleRequest,
    database_role_governance_service: DatabaseRoleGovernanceService =
        Depends(get_database_role_governance_service),
) -> GrantDatabaseRoleResponse:
    """
    Grant a deployed database role to an account role.

    Database roles cannot be granted directly to a user in Snowflake; they
    must land on an account role first, which is then granted to the user
    that needs the access.

    Args:
        database_name: Name of the database the role belongs to
        request: The database role and the account role to grant it to

    Returns:
        GrantDatabaseRoleResponse with the executed SQL and outcome
    """
    repo = database_role_governance_service.repo
    db_role_service = DatabaseRoleServiceImpl(repo, gateway=getattr(repo, "gateway", None))

    success, sql, error = db_role_service.grant_database_role_to_account_role(
        database_name, request.role_name, request.account_role_name)

    if success:
        return GrantDatabaseRoleResponse(
            success=True,
            database_name=database_name,
            role_name=request.role_name,
            account_role_name=request.account_role_name,
            sql=sql,
            message=(
                f"Granted {database_name}.{request.role_name} to role "
                f"{request.account_role_name}"
            ),
        )
    else:
        return GrantDatabaseRoleResponse(
            success=False,
            database_name=database_name,
            role_name=request.role_name,
            account_role_name=request.account_role_name,
            sql=sql,
            message=f"Failed to grant {request.role_name} to {request.account_role_name}",
            errors=[error] if error else None,
        )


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

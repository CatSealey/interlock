"""Grants management endpoints.

Split out of rbac.py; the router here is included by it, so paths and
registration order are unchanged.
"""


from fastapi import APIRouter, HTTPException, Depends

from src.domain.rbac.role_grants_service import RoleGrantsService
from src.api.dependencies import (
    get_role_grants_service,
)
from src.api.v1.rbac.schemas import (
    BulkGrantRequest,
    BulkOperationResponse,
    BulkRevokeRequest,
    GrantInfo,
    OperationResponse,
    PrivilegeGrantRequest,
    PrivilegePreviewRequest,
    PrivilegePreviewResponse,
    PrivilegeRevokeRequest,
    RoleGrantsResponse,
)

router = APIRouter(prefix="/api/v1/rbac", tags=["rbac"])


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

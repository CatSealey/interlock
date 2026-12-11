"""API endpoints for authentication policy management."""
# pylint: disable=duplicate-code
# The Pydantic request model intentionally mirrors the domain DTO's field
# shape; that similarity is a REST contract, not shared logic to extract.


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.dependencies import get_auth_network_service
from src.domain.auth_network.contracts import AuthenticationPolicyDTO
from src.domain.auth_network.services import AuthNetworkSecurityService

router = APIRouter(prefix="/api/v1/auth_network", tags=["auth_network"])


class CreateAuthPolicyRequest(BaseModel):
    """Request model for creating an authentication policy."""
    policy_id: str
    policy_name: str
    description: str | None = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: list[str] = []
    created_by: str | None = None
    enforcement_mode: str = "STRICT"
    client_types_allowed: list[str] = []
    attached_user_count: int = 0


@router.get("/auth-policies", response_model=list[AuthenticationPolicyDTO])
async def list_auth_policies(
    service: AuthNetworkSecurityService = Depends(get_auth_network_service)):
    """Return list auth policies."""
    return service.get_authentication_policies()


@router.post("/auth-policies", response_model=AuthenticationPolicyDTO)
async def create_auth_policy(
    request: CreateAuthPolicyRequest,
    service: AuthNetworkSecurityService = Depends(get_auth_network_service)):
    """Create or render create auth policy."""
    dto = AuthenticationPolicyDTO(
        policy_id=request.policy_id,
        policy_name=request.policy_name,
        description=request.description,
        requires_mfa=request.requires_mfa,
        requires_sso=request.requires_sso,
        ip_restricted=request.ip_restricted,
        allowed_auth_methods=request.allowed_auth_methods,
        created_by=request.created_by,
        enforcement_mode=request.enforcement_mode,
        client_types_allowed=request.client_types_allowed,
        attached_user_count=request.attached_user_count,
    )
    result = service.create_authentication_policy(dto)
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Unknown error"]))
    return result.value


@router.delete("/auth-policies/{policy_id}")
async def delete_auth_policy(
    policy_id: str,
    service: AuthNetworkSecurityService = Depends(get_auth_network_service)):
    """Delete an authentication policy."""
    result = service.delete_authentication_policy(policy_id)
    if not result.success:
        raise HTTPException(
            status_code=404, detail=", ".join(result.errors or ["Policy not found"]))
    return {"success": True}

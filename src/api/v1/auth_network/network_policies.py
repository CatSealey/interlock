"""API endpoints for network security policy management."""


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.dependencies import get_auth_network_service
from src.domain.auth_network.contracts import NetworkPolicyDTO
from src.domain.auth_network.services import AuthNetworkSecurityService

router = APIRouter(prefix="/api/v1/auth_network", tags=["auth_network"])


class CreateNetworkPolicyRequest(BaseModel):
    """Request model for creating a network policy."""
    policy_id: str
    policy_name: str
    policy_type: str = "network"
    description: str | None = None
    ip_whitelist_entries: list[str] = []
    vpc_rules: list[str] = []
    created_by: str | None = None
    scope: str = "ACCOUNT"
    bound_entities: list[str] = []
    blocked_ip_list: list[str] = []
    expiration_date: str | None = None


@router.get("/network-policies", response_model=list[NetworkPolicyDTO])
async def list_network_policies(
    service: AuthNetworkSecurityService = Depends(get_auth_network_service)):
    """Return list network policies."""
    return service.get_network_policies()


@router.post("/network-policies", response_model=NetworkPolicyDTO)
async def create_network_policy(
    request: CreateNetworkPolicyRequest,
    service: AuthNetworkSecurityService = Depends(get_auth_network_service)):
    """Create or render create network policy."""
    dto = NetworkPolicyDTO(
        policy_id=request.policy_id,
        policy_name=request.policy_name,
        policy_type=request.policy_type,
        description=request.description,
        ip_whitelist_entries=request.ip_whitelist_entries,
        vpc_rules=request.vpc_rules,
        created_by=request.created_by,
        scope=request.scope,
        bound_entities=request.bound_entities,
        blocked_ip_list=request.blocked_ip_list,
        expiration_date=request.expiration_date,
    )
    result = service.create_network_policy(dto)
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Unknown error"]))
    return result.value


@router.delete("/network-policies/{policy_id}")
async def delete_network_policy(
    policy_id: str,
    service: AuthNetworkSecurityService = Depends(get_auth_network_service)):
    """Delete a network policy."""
    result = service.delete_network_policy(policy_id)
    if not result.success:
        raise HTTPException(
            status_code=404, detail=", ".join(result.errors or ["Policy not found"]))
    return {"success": True}

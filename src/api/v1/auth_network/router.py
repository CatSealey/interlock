"""API endpoints for managing authentication and network security policies."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.auth_network.contracts import NetworkPolicyDTO, AuthenticationPolicyDTO
from src.api.dependencies import get_auth_network_service

router = APIRouter(prefix="/api/v1/auth_network", tags=["auth_network"])

class CreateNetworkPolicyRequest(BaseModel):
    """Request model for creating a network policy."""
    policy_id: str
    policy_name: str
    policy_type: str = "network"
    description: Optional[str] = None
    ip_whitelist_entries: List[str] = []
    vpc_rules: List[str] = []
    created_by: Optional[str] = None

class CreateAuthPolicyRequest(BaseModel):
    """Request model for creating an authentication policy."""
    policy_id: str
    policy_name: str
    description: Optional[str] = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: List[str] = []
    created_by: Optional[str] = None

@router.get("/network-policies", response_model=List[NetworkPolicyDTO])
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
        created_by=request.created_by
    )
    result = service.create_network_policy(dto)
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Unknown error"]))
    return result.value

@router.get("/auth-policies", response_model=List[AuthenticationPolicyDTO])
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
        created_by=request.created_by
    )
    result = service.create_authentication_policy(dto)
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Unknown error"]))
    return result.value

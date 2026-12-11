"""API endpoints for network topology exploration and stale-IP hygiene."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.application.auth_network_use_cases import (
    ListNetworkTopologyUseCase,
    ListNetworkTopologyRequest,
    PurgeStaleIPUseCase,
    PurgeStaleIPRequest,
)
from src.domain.auth_network.contracts import NetworkSubnetDTO
from src.domain.auth_network.network_explorer_service import NetworkExplorerService
from src.api.dependencies import get_network_explorer_service

router = APIRouter(prefix="/api/v1/auth_network/network-explorer", tags=["auth_network"])


class PurgeStaleIPBody(BaseModel):
    """Request model for purging a stale allowlisted CIDR."""
    is_nat_exception: bool = False
    is_owner_tagged: bool = False


@router.get("/topology", response_model=List[NetworkSubnetDTO])
async def get_network_topology(
    service: NetworkExplorerService = Depends(get_network_explorer_service)
) -> List[NetworkSubnetDTO]:
    """Return the subnet/CIDR analysis grid built from live login history."""
    use_case = ListNetworkTopologyUseCase(service)
    result = use_case.execute(ListNetworkTopologyRequest())
    if not result.success:
        raise HTTPException(
            status_code=502, detail=", ".join(result.errors or ["Failed to load topology"]))
    return result.subnets or []


@router.post("/{cidr:path}/purge")
async def purge_stale_ip(
    cidr: str,
    request: PurgeStaleIPBody,
    service: NetworkExplorerService = Depends(get_network_explorer_service)):
    """Purge a stale, unused allowlisted CIDR range."""
    use_case = PurgeStaleIPUseCase(service)
    result = use_case.execute(
        PurgeStaleIPRequest(
            cidr=cidr,
            is_nat_exception=request.is_nat_exception,
            is_owner_tagged=request.is_owner_tagged,
        )
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Purge failed"]))
    return {"success": True}

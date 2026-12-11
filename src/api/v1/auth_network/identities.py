"""API endpoints for the authentication identity roster."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.application.auth_network_use_cases import (
    ListIdentitiesUseCase,
    ListIdentitiesRequest,
    RemediateIdentityDriftUseCase,
    RemediateIdentityDriftRequest,
)
from src.domain.auth_network.contracts import IdentityDTO
from src.domain.auth_network.identity_service import IdentityService
from src.api.dependencies import get_identity_service

router = APIRouter(prefix="/api/v1/auth_network/identities", tags=["auth_network"])


class RemediateIdentityRequest(BaseModel):
    """Request model for remediating an identity drift finding."""
    action: str


@router.get("", response_model=List[IdentityDTO])
async def list_identities(
    service: IdentityService = Depends(get_identity_service)) -> List[IdentityDTO]:
    """Return the live authentication identity roster."""
    use_case = ListIdentitiesUseCase(service)
    result = use_case.execute(ListIdentitiesRequest())
    if not result.success:
        raise HTTPException(
            status_code=502, detail=", ".join(result.errors or ["Failed to load identities"]))
    return result.identities or []


@router.post("/{user_name}/remediate", response_model=IdentityDTO)
async def remediate_identity(
    user_name: str,
    request: RemediateIdentityRequest,
    service: IdentityService = Depends(get_identity_service)) -> IdentityDTO:
    """Remediate an identity's flagged security drift."""
    use_case = RemediateIdentityDriftUseCase(service)
    result = use_case.execute(
        RemediateIdentityDriftRequest(user_name=user_name, action=request.action)
    )
    if not result.success or result.identity is None:
        raise HTTPException(
            status_code=400, detail=", ".join(result.errors or ["Remediation failed"]))
    return result.identity

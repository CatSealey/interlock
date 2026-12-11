"""API endpoints for service principal / key-pair governance."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.application.auth_network_use_cases import (
    ListServicePrincipalsUseCase,
    ListServicePrincipalsRequest,
    RegisterServicePrincipalUseCase,
    RegisterServicePrincipalRequest,
    RotateKeyPairUseCase,
    RotateKeyPairRequest,
)
from src.domain.auth_network.contracts import ServicePrincipalDTO
from src.domain.auth_network.service_principal_service import ServicePrincipalService
from src.api.dependencies import get_auth_network_service_principal_service

router = APIRouter(prefix="/api/v1/auth_network/service-principals", tags=["auth_network"])


class RegisterServicePrincipalBody(BaseModel):
    """Request model for registering a service principal."""
    service_account_id: str
    owner_email: str
    auth_type: str = "KEY_PAIR"


class RotateKeyPairBody(BaseModel):
    """Request model for rotating a service principal's RSA key pair."""
    public_key_pem: str


@router.get("", response_model=List[ServicePrincipalDTO])
async def list_service_principals(
    service: ServicePrincipalService = Depends(get_auth_network_service_principal_service)
) -> List[ServicePrincipalDTO]:
    """Return the service principal registry."""
    use_case = ListServicePrincipalsUseCase(service)
    result = use_case.execute(ListServicePrincipalsRequest())
    if not result.success:
        raise HTTPException(
            status_code=502,
            detail=", ".join(result.errors or ["Failed to load service principals"]))
    return result.service_principals or []


@router.post("", response_model=ServicePrincipalDTO)
async def register_service_principal(
    request: RegisterServicePrincipalBody,
    service: ServicePrincipalService = Depends(get_auth_network_service_principal_service)
) -> ServicePrincipalDTO:
    """Register a service principal's owner metadata."""
    use_case = RegisterServicePrincipalUseCase(service)
    result = use_case.execute(
        RegisterServicePrincipalRequest(
            service_account_id=request.service_account_id,
            owner_email=request.owner_email,
            auth_type=request.auth_type,
        )
    )
    if not result.success or result.service_principal is None:
        raise HTTPException(
            status_code=400, detail=", ".join(result.errors or ["Registration failed"]))
    return result.service_principal


@router.post("/{account_id}/rotate-key", response_model=ServicePrincipalDTO)
async def rotate_key_pair(
    account_id: str,
    request: RotateKeyPairBody,
    service: ServicePrincipalService = Depends(get_auth_network_service_principal_service)
) -> ServicePrincipalDTO:
    """Rotate a service principal's RSA key pair with zero downtime."""
    use_case = RotateKeyPairUseCase(service)
    result = use_case.execute(
        RotateKeyPairRequest(service_account_id=account_id, public_key_pem=request.public_key_pem)
    )
    if not result.success or result.service_principal is None:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Rotation failed"]))
    return result.service_principal

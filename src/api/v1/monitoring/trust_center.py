"""API endpoints for Trust Center monitoring."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

from src.application.monitoring_use_cases import (
    ApproveTrustExceptionRequest,
    ApproveTrustExceptionUseCase,
    GetTrustFindingsRequest,
    GetTrustFindingsUseCase,
)
from src.domain.monitoring.contracts import TrustFindingDTO
from src.domain.monitoring.trust_center_service import TrustCenterService
from src.api.dependencies import get_trust_center_service
from src.api.pagination import PageParams, set_has_more_header

router = APIRouter(prefix="/api/v1/monitoring/trust-center", tags=["monitoring"])


class ExceptionRequest(BaseModel):
    """Request model for approving an exception or applying remediation."""
    justification: str = ""
    expires_at: str = ""
    apply_remediation_instead: bool = False


@router.get("/findings", response_model=List[TrustFindingDTO])
async def list_findings(
    response: Response,
    page_params: PageParams = Depends(),
    service: TrustCenterService = Depends(get_trust_center_service),
) -> List[TrustFindingDTO]:
    """Return Trust Center security findings, sorted by severity."""
    use_case = GetTrustFindingsUseCase(service)
    result = use_case.execute(
        GetTrustFindingsRequest(page=page_params.page, page_size=page_params.page_size)
    )
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    set_has_more_header(response, result.has_more)
    return result.items or []


@router.get("/score")
async def get_posture_score(
    service: TrustCenterService = Depends(get_trust_center_service),
) -> dict:
    """Return the overall Trust Center security posture score."""
    result = service.get_findings()
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    score = service.compute_posture_score(result.value.items if result.value else [])
    return {"score": score}


@router.post("/{finding_id}/exception")
async def approve_exception(
    finding_id: str,
    request: ExceptionRequest,
    service: TrustCenterService = Depends(get_trust_center_service),
) -> dict:
    """Approve a business exception with justification/expiration, or apply remediation."""
    use_case = ApproveTrustExceptionUseCase(service)
    result = use_case.execute(ApproveTrustExceptionRequest(
        finding_id=finding_id,
        justification=request.justification,
        expires_at=request.expires_at,
        apply_remediation_instead=request.apply_remediation_instead,
    ))
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return {"success": True}

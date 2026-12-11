"""API endpoints for RBAC Drift monitoring."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.application.monitoring_use_cases import (
    RemediateDriftRequest,
    RemediateDriftUseCase,
    RunDriftScanRequest,
    RunDriftScanUseCase,
)
from src.domain.monitoring.contracts import DriftFindingDTO
from src.domain.monitoring.rbac_drift_service import RbacDriftService
from src.domain.monitoring.validators import DEFAULT_LOOKBACK_HOURS_ALL
from src.api.dependencies import get_rbac_drift_service

router = APIRouter(prefix="/api/v1/monitoring/rbac-drift", tags=["monitoring"])


class RemediateFindingRequest(BaseModel):
    """Request model for remediating or acknowledging a drift finding."""
    acknowledge_as_baseline: bool = False


@router.get("/findings", response_model=List[DriftFindingDTO])
async def list_findings(
    service: RbacDriftService = Depends(get_rbac_drift_service),
) -> List[DriftFindingDTO]:
    """Return all persisted RBAC drift findings."""
    result = service.list_findings()
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.value or []


@router.post("/scan", response_model=List[DriftFindingDTO])
async def run_drift_scan(
    service: RbacDriftService = Depends(get_rbac_drift_service),
) -> List[DriftFindingDTO]:
    """Run all 9 RBAC drift detection categories."""
    use_case = RunDriftScanUseCase(service)
    result = use_case.execute(RunDriftScanRequest())
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Scan failed"]))
    return result.findings or []


@router.post("/{finding_id}/remediate")
async def remediate_finding(
    finding_id: str,
    request: RemediateFindingRequest,
    service: RbacDriftService = Depends(get_rbac_drift_service),
) -> dict:
    """Execute a finding's remediation DDL, or acknowledge it as the new baseline."""
    use_case = RemediateDriftUseCase(service)
    result = use_case.execute(RemediateDriftRequest(
        finding_id=finding_id, acknowledge_as_baseline=request.acknowledge_as_baseline,
    ))
    if not result.success:
        raise HTTPException(
            status_code=400, detail=", ".join(result.errors or ["Remediation failed"]))
    return {"success": True}


@router.get("/manual-activity")
async def get_manual_activity(
    hours: int = DEFAULT_LOOKBACK_HOURS_ALL,
    service: RbacDriftService = Depends(get_rbac_drift_service),
) -> dict:
    """Surface GRANT/REVOKE statements executed outside the centralized sync process."""
    result = service.track_manual_activity(hours=hours)
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return {"events": result.value or []}


@router.get("/periodic-review")
async def get_periodic_review(
    lookback_days: int = 7,
    service: RbacDriftService = Depends(get_rbac_drift_service),
) -> dict:
    """Generate the weekly/monthly RBAC periodic review report."""
    result = service.generate_periodic_review(lookback_days=lookback_days)
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.value or {}

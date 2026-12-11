"""API endpoints for unified audit/security telemetry."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.application.auth_network_use_cases import (
    ListAuditEventsUseCase,
    ListAuditEventsRequest,
    ExportAuditToSiemUseCase,
    ExportAuditToSiemRequest,
)
from src.domain.auth_network.contracts import AuditEventDTO
from src.domain.auth_network.audit_service import AuditService
from src.api.dependencies import get_audit_service

router = APIRouter(prefix="/api/v1/auth_network/audit", tags=["auth_network"])


class ExportAuditRequest(BaseModel):
    """Request model for exporting audit events to a SIEM destination."""
    destination: str
    hours: int = 24


@router.get("/events", response_model=List[AuditEventDTO])
async def list_audit_events(
    hours: int = 24,
    service: AuditService = Depends(get_audit_service)) -> List[AuditEventDTO]:
    """Return the unified audit event stream for the given lookback window."""
    use_case = ListAuditEventsUseCase(service)
    result = use_case.execute(ListAuditEventsRequest(hours=hours))
    if not result.success:
        raise HTTPException(
            status_code=502, detail=", ".join(result.errors or ["Failed to load audit events"]))
    return result.events or []


@router.post("/export")
async def export_audit_events(
    request: ExportAuditRequest,
    service: AuditService = Depends(get_audit_service)):
    """Export audit events to a configured SIEM destination."""
    use_case = ExportAuditToSiemUseCase(service)
    result = use_case.execute(
        ExportAuditToSiemRequest(destination=request.destination, hours=request.hours)
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Export failed"]))
    return {"success": True, "exported_count": result.exported_count}

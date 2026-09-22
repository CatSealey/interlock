"""API endpoints for Access History monitoring."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException

from src.application.monitoring_use_cases import (
    GetAccessHistoryRequest,
    GetAccessHistoryUseCase,
)
from src.domain.monitoring.contracts import AccessEventDTO
from src.domain.monitoring.access_history_service import AccessHistoryService
from src.domain.monitoring.validators import DEFAULT_LOOKBACK_HOURS_ALL
from src.api.dependencies import get_access_history_service

router = APIRouter(prefix="/api/v1/monitoring/access-history", tags=["monitoring"])


@router.get("/events", response_model=List[AccessEventDTO])
async def list_events(
    hours: int = DEFAULT_LOOKBACK_HOURS_ALL,
    column: Optional[str] = None,
    service: AccessHistoryService = Depends(get_access_history_service),
) -> List[AccessEventDTO]:
    """Return column-level access history events, optionally filtered by column name."""
    use_case = GetAccessHistoryUseCase(service)
    result = use_case.execute(GetAccessHistoryRequest(hours=hours, column_filter=column))
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.events or []


@router.get("/exfiltration", response_model=List[AccessEventDTO])
async def list_exfiltration_flags(
    service: AccessHistoryService = Depends(get_access_history_service),
) -> List[AccessEventDTO]:
    """Return events flagged as data-exfiltration risk."""
    result = service.get_exfiltration_flags()
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.value or []


@router.get("/{query_id}/lineage")
async def get_lineage(
    query_id: str,
    service: AccessHistoryService = Depends(get_access_history_service),
) -> Dict[str, Any]:
    """Return the base-table -> view -> query lineage flow for one event."""
    result = service.get_lineage(query_id)
    if not result.success:
        raise HTTPException(status_code=404, detail=", ".join(result.errors or ["Not found"]))
    return result.value or {}

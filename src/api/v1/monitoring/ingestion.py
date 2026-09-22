"""API endpoints for Data Ingestion monitoring."""

from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException

from src.application.monitoring_use_cases import (
    ControlPipeRequest,
    ControlPipeUseCase,
    GetIngestionFleetRequest,
    GetIngestionFleetUseCase,
)
from src.domain.monitoring.contracts import PipeStatusDTO
from src.domain.monitoring.data_ingestion_service import DataIngestionService
from src.domain.monitoring.validators import DEFAULT_LOOKBACK_HOURS_ALL
from src.api.dependencies import get_data_ingestion_service

router = APIRouter(prefix="/api/v1/monitoring/ingestion", tags=["monitoring"])


@router.get("/pipes", response_model=List[PipeStatusDTO])
async def list_pipes(
    hours: int = DEFAULT_LOOKBACK_HOURS_ALL,
    service: DataIngestionService = Depends(get_data_ingestion_service),
) -> List[PipeStatusDTO]:
    """Return Snowpipe fleet status."""
    use_case = GetIngestionFleetUseCase(service)
    result = use_case.execute(GetIngestionFleetRequest(hours=hours))
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.pipes or []


@router.post("/pipes/{pipe_name}/refresh")
async def refresh_pipe(
    pipe_name: str,
    service: DataIngestionService = Depends(get_data_ingestion_service),
) -> Dict[str, bool]:
    """ALTER PIPE <name> REFRESH"""
    return _run_control(service, pipe_name, "REFRESH")


@router.post("/pipes/{pipe_name}/pause")
async def pause_pipe(
    pipe_name: str,
    service: DataIngestionService = Depends(get_data_ingestion_service),
) -> Dict[str, bool]:
    """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = TRUE"""
    return _run_control(service, pipe_name, "PAUSE")


@router.post("/pipes/{pipe_name}/resume")
async def resume_pipe(
    pipe_name: str,
    service: DataIngestionService = Depends(get_data_ingestion_service),
) -> Dict[str, bool]:
    """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = FALSE"""
    return _run_control(service, pipe_name, "RESUME")


def _run_control(
    service: DataIngestionService, pipe_name: str, action: str
) -> Dict[str, bool]:
    """Shared control-endpoint handler for pipe lifecycle actions."""
    use_case = ControlPipeUseCase(service)
    result = use_case.execute(ControlPipeRequest(pipe_name=pipe_name, action=action))
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return {"success": True}

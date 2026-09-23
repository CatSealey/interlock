"""API endpoints for Task Monitoring."""

from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, Response

from src.application.monitoring_use_cases import (
    ControlTaskRequest,
    ControlTaskUseCase,
    GetTaskFleetRequest,
    GetTaskFleetUseCase,
)
from src.domain.monitoring.contracts import TaskExecutionDTO
from src.domain.monitoring.task_monitoring_service import TaskMonitoringService
from src.domain.monitoring.validators import DEFAULT_LOOKBACK_HOURS_ALL
from src.api.dependencies import get_task_monitoring_service
from src.api.pagination import PageParams, set_has_more_header

router = APIRouter(prefix="/api/v1/monitoring/tasks", tags=["monitoring"])


@router.get("", response_model=List[TaskExecutionDTO])
async def list_tasks(
    response: Response,
    hours: int = DEFAULT_LOOKBACK_HOURS_ALL,
    page_params: PageParams = Depends(),
    service: TaskMonitoringService = Depends(get_task_monitoring_service),
) -> List[TaskExecutionDTO]:
    """Return the account-wide task fleet."""
    use_case = GetTaskFleetUseCase(service)
    result = use_case.execute(GetTaskFleetRequest(
        hours=hours, page=page_params.page, page_size=page_params.page_size
    ))
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    set_has_more_header(response, result.has_more)
    return result.items or []


@router.get("/{task_name}/dag")
async def get_task_dag(
    task_name: str,
    service: TaskMonitoringService = Depends(get_task_monitoring_service),
) -> Dict[str, Any]:
    """Return the cascade/DAG view for a single task."""
    result = service.get_dag(task_name)
    if not result.success:
        raise HTTPException(status_code=404, detail=", ".join(result.errors or ["Not found"]))
    return result.value or {}


@router.post("/{task_name}/resume")
async def resume_task(
    task_name: str,
    service: TaskMonitoringService = Depends(get_task_monitoring_service),
) -> Dict[str, bool]:
    """ALTER TASK <name> RESUME"""
    return _run_control(service, task_name, "RESUME")


@router.post("/{task_name}/suspend")
async def suspend_task(
    task_name: str,
    service: TaskMonitoringService = Depends(get_task_monitoring_service),
) -> Dict[str, bool]:
    """ALTER TASK <name> SUSPEND"""
    return _run_control(service, task_name, "SUSPEND")


@router.post("/{task_name}/execute")
async def execute_task(
    task_name: str,
    service: TaskMonitoringService = Depends(get_task_monitoring_service),
) -> Dict[str, bool]:
    """EXECUTE TASK <name>"""
    return _run_control(service, task_name, "EXECUTE")


def _run_control(
    service: TaskMonitoringService, task_name: str, action: str
) -> Dict[str, bool]:
    """Shared control-endpoint handler for task lifecycle actions."""
    use_case = ControlTaskUseCase(service)
    result = use_case.execute(ControlTaskRequest(task_name=task_name, action=action))
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return {"success": True}

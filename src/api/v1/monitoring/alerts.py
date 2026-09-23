"""API endpoints for Alert Monitoring."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

from src.application.monitoring_use_cases import (
    ControlAlertRequest,
    ControlAlertUseCase,
    GetAlertFleetRequest,
    GetAlertFleetUseCase,
)
from src.domain.monitoring.contracts import AlertExecutionDTO
from src.domain.monitoring.alert_monitoring_service import AlertMonitoringService
from src.domain.monitoring.validators import DEFAULT_LOOKBACK_HOURS_ALL
from src.api.dependencies import get_alert_monitoring_service
from src.api.pagination import PageParams, set_has_more_header

router = APIRouter(prefix="/api/v1/monitoring/alerts", tags=["monitoring"])


class ModifyConditionRequest(BaseModel):
    """Request model for modifying an alert's condition SQL."""
    condition_sql: str


class TestConditionRequest(BaseModel):
    """Request model for dry-run testing an alert's condition SQL."""
    condition_sql: str


@router.get("", response_model=List[AlertExecutionDTO])
async def list_alerts(
    response: Response,
    hours: int = DEFAULT_LOOKBACK_HOURS_ALL,
    page_params: PageParams = Depends(),
    service: AlertMonitoringService = Depends(get_alert_monitoring_service),
) -> List[AlertExecutionDTO]:
    """Return the account-wide alert fleet."""
    use_case = GetAlertFleetUseCase(service)
    result = use_case.execute(GetAlertFleetRequest(
        hours=hours, page=page_params.page, page_size=page_params.page_size
    ))
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    set_has_more_header(response, result.has_more)
    return result.items or []


@router.post("/{alert_name}/resume")
async def resume_alert(
    alert_name: str,
    service: AlertMonitoringService = Depends(get_alert_monitoring_service),
) -> Dict[str, bool]:
    """ALTER ALERT <name> RESUME"""
    return _run_control(service, alert_name, "RESUME")


@router.post("/{alert_name}/suspend")
async def suspend_alert(
    alert_name: str,
    service: AlertMonitoringService = Depends(get_alert_monitoring_service),
) -> Dict[str, bool]:
    """ALTER ALERT <name> SUSPEND"""
    return _run_control(service, alert_name, "SUSPEND")


@router.post("/{alert_name}/modify-condition")
async def modify_condition(
    alert_name: str,
    request: ModifyConditionRequest,
    service: AlertMonitoringService = Depends(get_alert_monitoring_service),
) -> Dict[str, bool]:
    """ALTER ALERT <name> MODIFY CONDITION ..."""
    return _run_control(service, alert_name, "MODIFY_CONDITION", request.condition_sql)


@router.post("/{alert_name}/test-condition")
async def test_condition(
    alert_name: str,
    request: TestConditionRequest,
    service: AlertMonitoringService = Depends(get_alert_monitoring_service),
) -> Dict[str, Any]:
    """Dry-run an alert's condition SQL in a sandbox without firing its action."""
    use_case = ControlAlertUseCase(service)
    result = use_case.execute(ControlAlertRequest(
        alert_name=alert_name, action="TEST_CONDITION", condition_sql=request.condition_sql,
    ))
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return result.condition_result or {}


def _run_control(
    service: AlertMonitoringService,
    alert_name: str,
    action: str,
    condition_sql: Optional[str] = None,
) -> Dict[str, bool]:
    """Shared control-endpoint handler for alert lifecycle actions."""
    use_case = ControlAlertUseCase(service)
    result = use_case.execute(ControlAlertRequest(
        alert_name=alert_name, action=action, condition_sql=condition_sql,
    ))
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return {"success": True}

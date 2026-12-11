"""API endpoints for Monitoring Configuration & Dashboard."""


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.dependencies import get_monitoring_config_service, get_monitoring_dashboard_service
from src.application.monitoring_use_cases import (
    GetDashboardSummaryRequest,
    GetDashboardSummaryUseCase,
    GetMonitoringConfigRequest,
    GetMonitoringConfigUseCase,
    UpdateMonitoringConfigRequest,
    UpdateMonitoringConfigUseCase,
)
from src.domain.monitoring.contracts import DashboardSummaryDTO, MonitoringConfigDTO
from src.domain.monitoring.monitoring_config_service import MonitoringConfigService
from src.domain.monitoring.monitoring_dashboard_service import MonitoringDashboardService

router = APIRouter(prefix="/api/v1/monitoring/config", tags=["monitoring"])


class UpdateConfigRequest(BaseModel):
    """Request model for updating monitoring configuration."""
    assigned_warehouse: str
    monthly_credit_cap: int
    schedules: dict[str, str]
    log_retention_days: int


@router.get("", response_model=MonitoringConfigDTO)
async def get_config(
    service: MonitoringConfigService = Depends(get_monitoring_config_service),
) -> MonitoringConfigDTO:
    """Return the current monitoring configuration."""
    use_case = GetMonitoringConfigUseCase(service)
    result = use_case.execute(GetMonitoringConfigRequest())
    if not result.success or result.config is None:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.config


@router.put("", response_model=MonitoringConfigDTO)
async def update_config(
    request: UpdateConfigRequest,
    service: MonitoringConfigService = Depends(get_monitoring_config_service),
) -> MonitoringConfigDTO:
    """Update the monitoring configuration (schedules, credit cap, retention)."""
    use_case = UpdateMonitoringConfigUseCase(service)
    result = use_case.execute(UpdateMonitoringConfigRequest(
        assigned_warehouse=request.assigned_warehouse,
        monthly_credit_cap=request.monthly_credit_cap,
        schedules=request.schedules,
        log_retention_days=request.log_retention_days,
    ))
    if not result.success or result.config is None:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return result.config


@router.get("/dashboard", response_model=DashboardSummaryDTO)
async def get_dashboard(
    service: MonitoringDashboardService = Depends(get_monitoring_dashboard_service),
) -> DashboardSummaryDTO:
    """Return the consolidated executive observability dashboard summary."""
    use_case = GetDashboardSummaryUseCase(service)
    result = use_case.execute(GetDashboardSummaryRequest())
    if not result.success or result.summary is None:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.summary

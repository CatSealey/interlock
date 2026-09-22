"""API endpoints for Login History monitoring."""

from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException

from src.application.monitoring_use_cases import (
    BlockIpRequest,
    BlockIpUseCase,
    GetLoginAnomaliesRequest,
    GetLoginAnomaliesUseCase,
)
from src.domain.monitoring.contracts import LoginAnomalyDTO
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.validators import DEFAULT_LOOKBACK_HOURS_ALL
from src.api.dependencies import get_login_history_service

router = APIRouter(prefix="/api/v1/monitoring/login-history", tags=["monitoring"])


@router.get("/anomalies", response_model=List[LoginAnomalyDTO])
async def list_anomalies(
    hours: int = DEFAULT_LOOKBACK_HOURS_ALL,
    service: LoginHistoryService = Depends(get_login_history_service),
) -> List[LoginAnomalyDTO]:
    """Return failed login events, flagged for brute-force activity."""
    use_case = GetLoginAnomaliesUseCase(service)
    result = use_case.execute(GetLoginAnomaliesRequest(hours=hours))
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.anomalies or []


@router.post("/{ip_address}/block")
async def block_ip(
    ip_address: str,
    service: LoginHistoryService = Depends(get_login_history_service),
) -> Dict[str, bool]:
    """1-click block: add the IP to the account's network policy blocklist."""
    use_case = BlockIpUseCase(service)
    result = use_case.execute(BlockIpRequest(ip_address=ip_address))
    if not result.success:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return {"success": True}

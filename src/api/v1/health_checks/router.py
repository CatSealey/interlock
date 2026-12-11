"""API endpoints for health checks."""

import dataclasses
from collections.abc import Mapping
from datetime import datetime
from enum import Enum
from typing import Any

from fastapi import APIRouter, Depends

from src.api.dependencies import get_health_check_service
from src.api.v1.health_checks.schemas import (
    AcknowledgeRequest,
    AcknowledgeResponse,
    DormancyScanRequest,
    HealthOverviewResponse,
    HealthScoreResponse,
    PrivilegeScanRequest,
    ScanDefinitionResponse,
    ScanRunResponse,
    ViolationResponse,
)
from src.api.v1.result_http import require, unwrap
from src.domain.core.contracts import Result
from src.domain.health_checks.models import ScanType
from src.domain.health_checks.services import HealthCheckService

router = APIRouter(prefix="/api/v1/health_checks", tags=["health_checks"])

# The domain scanners are placeholders (they return empty lists without
# querying SNOWFLAKE.ACCOUNT_USAGE). Flip per-scan when a real query lands.
SCANNERS_IMPLEMENTED = False
NOT_IMPLEMENTED_MESSAGE = (
    "This scanner is not yet implemented: it does not query Snowflake, so an empty "
    "result means no data, not that the account is healthy."
)


def _jsonable(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def _as_row(value: Any) -> dict[str, Any]:
    """A violation as a plain dict, whether it is a dataclass instance or a mapping."""
    if isinstance(value, Mapping):
        return dict(value)
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return dataclasses.asdict(value)
    raise TypeError(f"Cannot convert {type(value).__name__} to a violation row")


def _scan_response(scan_id: str, scan_type: ScanType, result: Result[list[Any]]) -> ScanRunResponse:
    violations = unwrap(result)
    rows: list[dict[str, Any]] = [_jsonable(_as_row(v)) for v in violations]
    return ScanRunResponse(
        scan_id=scan_id,
        scan_type=scan_type.value,
        implemented=SCANNERS_IMPLEMENTED,
        message=(
            f"Found {len(rows)} issue(s)." if SCANNERS_IMPLEMENTED else NOT_IMPLEMENTED_MESSAGE),
        violations=rows,
        violation_count=len(rows),
    )


@router.get("/overview", response_model=HealthOverviewResponse)
async def get_overview(
    service: HealthCheckService = Depends(get_health_check_service),
) -> HealthOverviewResponse:
    """Overall health status across all scans."""
    status = service.get_overall_health()
    return HealthOverviewResponse(
        overall_score=status.overall_score,
        status=status.status,
        dormancy_issues=status.dormancy_issues,
        privilege_issues=status.privilege_issues,
        network_issues=status.network_issues,
        recommendations=list(status.recommendations),
        has_scans=status.status != "unknown",
    )


@router.post("/scans/dormancy", response_model=ScanRunResponse)
async def scan_dormancy(
    body: DormancyScanRequest,
    service: HealthCheckService = Depends(get_health_check_service),
) -> ScanRunResponse:
    """Scan for inactive users and dormant roles."""
    users = service.scan_inactive_users("dormancy_check", body.inactive_days_threshold)
    roles = service.scan_dormant_roles("dormancy_check", body.dormant_days_threshold)
    combined: Result[list[Any]] = Result.ok(unwrap(users) + unwrap(roles))
    return _scan_response("dormancy_check", ScanType.DORMANCY_SWEEPER, combined)


@router.post("/scans/privilege", response_model=ScanRunResponse)
async def scan_privilege(
    body: PrivilegeScanRequest,
    service: HealthCheckService = Depends(get_health_check_service),
) -> ScanRunResponse:
    """Scan ACCOUNTADMIN / high-privilege distribution."""
    result = service.scan_privilege_footprint("privilege_check", body.accountadmin_limit)
    return _scan_response("privilege_check", ScanType.PRIVILEGE_FOOTPRINT, result)


@router.post("/scans/future-grants", response_model=ScanRunResponse)
async def scan_future_grants(
    service: HealthCheckService = Depends(get_health_check_service),
) -> ScanRunResponse:
    """Verify FUTURE GRANTS alignment."""
    result = service.scan_future_grants("future_grants_check")
    return _scan_response("future_grants_check", ScanType.FUTURE_GRANTS, result)


@router.post("/scans/network", response_model=ScanRunResponse)
async def scan_network(
    service: HealthCheckService = Depends(get_health_check_service),
) -> ScanRunResponse:
    """Audit network policies and data shares."""
    result = service.scan_network_perimeter("network_check")
    return _scan_response("network_check", ScanType.NETWORK_PERIMETER, result)


@router.post("/scans/resource", response_model=ScanRunResponse)
async def scan_resource(
    service: HealthCheckService = Depends(get_health_check_service),
) -> ScanRunResponse:
    """Audit compute resource efficiency."""
    result = service.scan_resource_usage("resource_check")
    return _scan_response("resource_check", ScanType.RESOURCE_AUDITOR, result)


@router.get("/scans", response_model=list[ScanDefinitionResponse])
async def list_scans(
    service: HealthCheckService = Depends(get_health_check_service),
) -> list[ScanDefinitionResponse]:
    """List stored scan definitions."""
    return [ScanDefinitionResponse(**dataclasses.asdict(s)) for s in service.get_all_scans()]


@router.get("/scans/{scan_id}/score", response_model=HealthScoreResponse)
async def get_scan_score(
    scan_id: str,
    service: HealthCheckService = Depends(get_health_check_service),
) -> HealthScoreResponse:
    """Health score for a stored scan (404 if unknown)."""
    result = require(service.calculate_health_score(scan_id), f"Scan '{scan_id}' not found")
    return HealthScoreResponse(
        scan_id=result.scan_id,
        scan_type=result.scan_type.value,
        status=result.status.value,
        health_score=result.health_score,
        total_violations=result.total_violations,
        critical_count=result.critical_count,
        high_count=result.high_count,
        medium_count=result.medium_count,
        low_count=result.low_count,
        info_count=result.info_count,
    )


@router.get("/violations", response_model=list[ViolationResponse])
async def list_violations(
    scan_id: str | None = None,
    severity: str | None = None,
    service: HealthCheckService = Depends(get_health_check_service),
) -> list[ViolationResponse]:
    """Stored violations filtered by scan or severity (one filter required)."""
    if scan_id:
        rows = service.get_violations_by_scan(scan_id)
    elif severity:
        rows = service.get_violations_by_severity(severity.upper())
    else:
        rows = []
    return [ViolationResponse(**r) for r in rows]


@router.post("/violations/{violation_id}/acknowledge", response_model=AcknowledgeResponse)
async def acknowledge_violation(
    violation_id: str,
    body: AcknowledgeRequest,
    service: HealthCheckService = Depends(get_health_check_service),
) -> AcknowledgeResponse:
    """Acknowledge a violation."""
    unwrap(service.acknowledge_violation(violation_id, body.notes))
    return AcknowledgeResponse(success=True)

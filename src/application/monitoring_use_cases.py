"""Monitoring Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from uuid import uuid4
from datetime import datetime  # noqa: F401 - used in execute methods

from src.domain.monitoring.contracts import MetricDTO, AlertDTO
from src.domain.monitoring.services import MonitoringService
from src.domain.core.exceptions import AppError


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass
class CollectMetricsRequest:
    """Request to collect monitoring metrics"""
    metric_name: str
    metric_type: str
    value: float
    unit: Optional[str] = None
    description: Optional[str] = None


@dataclass
class CollectMetricsResponse:
    """Response from metric collection"""
    success: bool
    metric: Optional[MetricDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class CreateAlertRequest:
    """Request to create alert"""
    alert_name: str
    metric_id: str
    severity: str
    threshold: Optional[float] = None
    current_value: Optional[float] = None
    description: Optional[str] = None


@dataclass
class CreateAlertResponse:
    """Response from alert creation"""
    success: bool
    alert: Optional[AlertDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class AcknowledgeAlertRequest:
    """Request to acknowledge alert"""
    alert_id: str
    acknowledged_by: str


@dataclass
class AcknowledgeAlertResponse:
    """Response from alert acknowledgement"""
    success: bool
    alert: Optional[AlertDTO] = None
    errors: Optional[List[str]] = None


@dataclass
class ResolveAlertRequest:
    """Request to resolve alert"""
    alert_id: str
    resolved_by: str


@dataclass
class ResolveAlertResponse:
    """Response from alert resolution"""
    success: bool
    alert: Optional[AlertDTO] = None
    errors: Optional[List[str]] = None


@dataclass
class GetHealthScoreRequest:
    """Request to get governance health score"""


@dataclass
class GetHealthScoreResponse:
    """Response with health score"""
    success: bool
    health_score: Optional[float] = None
    health_status: Optional[str] = None
    critical_issues: Optional[Dict[str, Any]] = None
    errors: Optional[List[str]] = None


# ============================================================================
# USE CASES
# ============================================================================

class CollectMetricsUseCase:
    """Use case for collecting monitoring metrics"""

    def __init__(self, monitoring_service: MonitoringService) -> None:
        """Initialize the component."""
        self.monitoring_service = monitoring_service

    def execute(self, request: CollectMetricsRequest) -> CollectMetricsResponse:
        """Execute metric collection"""
        try:
            # Generate metric ID
            metric_id = str(uuid4())

            # Create metric DTO
            metric_dto = MetricDTO(
                metric_id=metric_id,
                metric_name=request.metric_name,
                metric_type=request.metric_type,
                value=request.value,
                unit=request.unit,
                description=request.description,
                measured_at=datetime.now().isoformat(),
                is_enabled=True,
            )

            # Execute business logic
            result = self.monitoring_service.record_metric(metric_dto)

            if result.is_success():
                return CollectMetricsResponse(
                    success=True,
                    metric=result.value,
                )
            else:
                return CollectMetricsResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return CollectMetricsResponse(
                success=False,
                errors=[f"Failed to collect metric: {str(e)}"],
            )


class CreateAlertUseCase:
    """Use case for creating alerts"""

    def __init__(self, monitoring_service: MonitoringService) -> None:
        """Initialize the component."""
        self.monitoring_service = monitoring_service

    def execute(self, request: CreateAlertRequest) -> CreateAlertResponse:
        """Execute alert creation"""
        try:
            # Generate alert ID
            alert_id = str(uuid4())

            # Create alert DTO
            alert_dto = AlertDTO(
                alert_id=alert_id,
                alert_name=request.alert_name,
                metric_id=request.metric_id,
                severity=request.severity,
                status="ACTIVE",
                threshold=request.threshold,
                current_value=request.current_value,
                description=request.description,
                triggered_at=datetime.now().isoformat(),
            )

            # Execute business logic
            result = self.monitoring_service.create_alert(alert_dto)

            if result.is_success():
                return CreateAlertResponse(
                    success=True,
                    alert=result.value,
                )
            else:
                return CreateAlertResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return CreateAlertResponse(
                success=False,
                errors=[f"Failed to create alert: {str(e)}"],
            )


class AcknowledgeAlertUseCase:
    """Use case for acknowledging alerts"""

    def __init__(self, monitoring_service: MonitoringService) -> None:
        """Initialize the component."""
        self.monitoring_service = monitoring_service

    def execute(self, request: AcknowledgeAlertRequest) -> AcknowledgeAlertResponse:
        """Execute alert acknowledgement"""
        try:
            result = self.monitoring_service.acknowledge_alert(
                request.alert_id,
                request.acknowledged_by,
            )

            if result.is_success():
                return AcknowledgeAlertResponse(
                    success=True,
                    alert=result.value,
                )
            else:
                return AcknowledgeAlertResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return AcknowledgeAlertResponse(
                success=False,
                errors=[f"Failed to acknowledge alert: {str(e)}"],
            )


class ResolveAlertUseCase:
    """Use case for resolving alerts"""

    def __init__(self, monitoring_service: MonitoringService) -> None:
        """Initialize the component."""
        self.monitoring_service = monitoring_service

    def execute(self, request: ResolveAlertRequest) -> ResolveAlertResponse:
        """Execute alert resolution"""
        try:
            result = self.monitoring_service.resolve_alert(
                request.alert_id,
                request.resolved_by,
            )

            if result.is_success():
                return ResolveAlertResponse(
                    success=True,
                    alert=result.value,
                )
            else:
                return ResolveAlertResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return ResolveAlertResponse(
                success=False,
                errors=[f"Failed to resolve alert: {str(e)}"],
            )


class GetHealthScoreUseCase:
    """Use case for getting governance health score"""

    def __init__(self, monitoring_service: MonitoringService) -> None:
        """Initialize the component."""
        self.monitoring_service = monitoring_service

    def execute(self, _request: GetHealthScoreRequest) -> GetHealthScoreResponse:
        """Execute health score calculation.

        Takes a request argument for the same execute(request) shape as the
        other use cases in this module, even though this one has nothing to read.
        """
        try:
            # Calculate health score
            health_score = self.monitoring_service.calculate_governance_health_score()

            # Determine status
            if health_score >= 90:
                health_status = "EXCELLENT"
            elif health_score >= 80:
                health_status = "GOOD"
            elif health_score >= 70:
                health_status = "FAIR"
            else:
                health_status = "POOR"

            # Get critical issues
            critical_issues = self.monitoring_service.get_critical_health_issues()

            return GetHealthScoreResponse(
                success=True,
                health_score=health_score,
                health_status=health_status,
                critical_issues=critical_issues,
            )

        except AppError as e:
            return GetHealthScoreResponse(
                success=False,
                errors=[f"Failed to calculate health score: {str(e)}"],
            )

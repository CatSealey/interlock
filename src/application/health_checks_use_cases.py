"""Health Checks Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List
from src.domain.health_checks.contracts import HealthScanDefinitionDTO
from src.domain.health_checks.services import HealthCheckService
from src.domain.core.exceptions import AppError


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass
class StartScanRequest:
    """DTO for starting a health scan"""
    scan_id: str
    scan_type: str
    scan_name: str


@dataclass
class StartScanResponse:
    """DTO for scan start response"""
    success: bool
    scan_id: Optional[str] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        if self.errors is None:
            return ""
        return " | ".join(self.errors)


@dataclass
class ReviewViolationRequest:
    """DTO for reviewing a violation"""
    violation_id: str
    notes: Optional[str] = None
    acknowledged: bool = True


@dataclass
class ReviewViolationResponse:
    """DTO for violation review response"""
    success: bool
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        if self.errors is None:
            return ""
        return " | ".join(self.errors)


@dataclass
class HealthScoreRequest:
    """DTO for retrieving health score"""
    scan_id: str


@dataclass
class HealthScoreResponse:
    """DTO for health score response"""
    success: bool
    health_score: Optional[float] = None
    total_violations: Optional[int] = None
    critical_count: Optional[int] = None
    high_count: Optional[int] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        if self.errors is None:
            return ""
        return " | ".join(self.errors)


# ============================================================================
# USE CASES
# ============================================================================

class ScanHealthUseCase:
    """Use case for starting a health scan"""

    def __init__(self, health_check_service: HealthCheckService) -> None:
        """Initialize the component."""
        self.health_check_service = health_check_service

    def execute(self, request: StartScanRequest) -> StartScanResponse:
        """Execute health scan"""
        try:
            # Validate request
            if not request.scan_id:
                return StartScanResponse(success=False, errors=["Scan ID required"])

            if not request.scan_type:
                return StartScanResponse(success=False, errors=["Scan type required"])

            # Create scan definition DTO
            scan_dto = HealthScanDefinitionDTO(
                scan_id=request.scan_id,
                scan_type=request.scan_type,
                scan_name=request.scan_name,
                status="PENDING",
            )

            # Execute business logic
            result = self.health_check_service.create_scan(scan_dto)

            if result and result.is_success():
                if result.value is None:
                    return StartScanResponse(
                        success=False, errors=["Scan creation returned no value"])
                return StartScanResponse(
                    success=True,
                    scan_id=result.value.scan_id,
                )
            else:
                error_list = (
                    result.errors if result and
                    result.errors is not None else []) or ["Unknown error"]
                return StartScanResponse(
                    success=False,
                    errors=error_list,
                )

        except AppError as e:
            return StartScanResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )


class ReviewViolationUseCase:
    """Use case for reviewing and acknowledging violations"""

    def __init__(self, health_check_service: HealthCheckService) -> None:
        """Initialize the component."""
        self.health_check_service = health_check_service

    def execute(self, request: ReviewViolationRequest) -> ReviewViolationResponse:
        """Execute violation review"""
        try:
            # Validate request
            if not request.violation_id:
                return ReviewViolationResponse(success=False, errors=["Violation ID required"])

            # Execute business logic
            result = self.health_check_service.acknowledge_violation(
                request.violation_id,
                request.notes,
            )

            if result and result.is_success():
                if result.value is None:
                    return ReviewViolationResponse(
                        success=False, errors=["Violation acknowledgement returned no value"])
                return ReviewViolationResponse(success=True)
            else:
                error_list = (
                    result.errors if result and
                    result.errors is not None else []) or ["Unknown error"]
                return ReviewViolationResponse(
                    success=False,
                    errors=error_list,
                )

        except AppError as e:
            return ReviewViolationResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )


class GetHealthScoreUseCase:
    """Use case for retrieving health score"""

    def __init__(self, health_check_service: HealthCheckService) -> None:
        """Initialize the component."""
        self.health_check_service = health_check_service

    def execute(self, request: HealthScoreRequest) -> HealthScoreResponse:
        """Execute health score calculation"""
        try:
            # Validate request
            if not request.scan_id:
                return HealthScoreResponse(success=False, errors=["Scan ID required"])

            # Execute business logic
            result = self.health_check_service.calculate_health_score(request.scan_id)

            if result and result.is_success():
                score = result.value
                if score is None:
                    return HealthScoreResponse(
                        success=False, errors=["Health score calculation returned no value"])
                return HealthScoreResponse(
                    success=True,
                    health_score=score.health_score if score else None,
                    total_violations=score.total_violations if score else None,
                    critical_count=score.critical_count if score else None,
                    high_count=score.high_count if score else None,
                )
            else:
                error_list = (
                    result.errors if result and
                    result.errors is not None else []) or ["Unknown error"]
                return HealthScoreResponse(
                    success=False,
                    errors=error_list,
                )

        except AppError as e:
            return HealthScoreResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )

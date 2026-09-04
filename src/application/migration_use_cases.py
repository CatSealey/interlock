"""Migration Use Cases - Application orchestration layer"""

from dataclasses import dataclass
from typing import List, Optional
from uuid import uuid4
from datetime import datetime, timezone

from src.domain.migration.models import (
    MigrationPlan, AssessmentResult,
    ValidationResult, NormalizationResult, MigrationStatus, PhaseStatus,
    ValidationCheckType, AssessmentType
)
from src.domain.migration.validators import MigrationValidator
from src.domain.migration.services import MigrationService
from src.domain.core.exceptions import AppError


# ============================================================================
# REQUEST/RESPONSE OBJECTS
# ============================================================================

@dataclass
class CreatePlanRequest:
    """Request to create migration plan"""
    plan_name: str
    source_system: str
    target_system: str
    description: Optional[str] = None
    business_owner: Optional[str] = None


@dataclass
class CreatePlanResponse:
    """Response from plan creation"""
    success: bool
    plan_id: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class AssessEnvironmentRequest:
    """Request to assess legacy environment"""
    plan_id: str
    assessment_types: List[str]


@dataclass
class AssessEnvironmentResponse:
    """Response from environment assessment"""
    success: bool
    assessment_id: Optional[str] = None
    total_findings: int = 0
    error_message: Optional[str] = None


@dataclass
class ImportAndNormalizeRequest:
    """Request to import and normalize roles"""
    plan_id: str
    override_conflicts: bool = True
    preserve_hierarchy: bool = True


@dataclass
class ImportAndNormalizeResponse:
    """Response from import/normalization"""
    success: bool
    import_id: Optional[str] = None
    total_roles: int = 0
    successfully_mapped: int = 0
    conflicts_resolved: int = 0
    error_message: Optional[str] = None


@dataclass
class ExecuteMigrationRequest:
    """Request to execute phase"""
    plan_id: str
    phase_number: int


@dataclass
class ExecuteMigrationResponse:
    """Response from phase execution"""
    success: bool
    phase_id: Optional[str] = None
    rollback_point: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class ValidateMigrationRequest:
    """Request to validate migration"""
    plan_id: str
    check_types: List[str]


@dataclass
class ValidateMigrationResponse:
    """Response from validation"""
    success: bool
    validation_count: int = 0
    passed_count: int = 0
    failed_count: int = 0
    error_message: Optional[str] = None


# ============================================================================
# USE CASES
# ============================================================================

class CreateMigrationPlanUseCase:
    """Use case for creating migration plans"""

    def __init__(self, migration_service: MigrationService) -> None:
        """Initialize the component."""
        self.service = migration_service

    def execute(self, request: CreatePlanRequest) -> CreatePlanResponse:
        """Execute plan creation"""
        try:
            plan = MigrationPlan(
                plan_id=str(uuid4()),
                plan_name=request.plan_name,
                source_system=request.source_system,
                target_system=request.target_system,
                status=MigrationStatus.PENDING,
                description=request.description,
                created_by=request.business_owner,
                business_owner=request.business_owner,
            )

            result = self.service.create_plan(plan)

            if result.is_success():
                return CreatePlanResponse(success=True, plan_id=plan.plan_id)
            else:
                return CreatePlanResponse(
                    success=False, error_message=" | ".join(result.errors or []))

        except AppError as e:
            return CreatePlanResponse(success=False, error_message=f"Unexpected error: {str(e)}")


class AssessEnvironmentUseCase:
    """Use case for assessing legacy environment"""

    def __init__(self, migration_service: MigrationService) -> None:
        """Initialize the component."""
        self.service = migration_service

    def execute(self, request: AssessEnvironmentRequest) -> AssessEnvironmentResponse:
        """Execute environment assessment"""
        try:
            result = self.service.get_plan(request.plan_id)
            if not result.is_success():
                return AssessEnvironmentResponse(
                    success=False,
                    error_message=" | ".join(result.errors or [])
                )

            plan = result.data
            assert plan is not None

            # Create assessment result
            assessment = AssessmentResult(
                assessment_id=str(uuid4()),
                migration_plan_id=request.plan_id,
                assessment_types=[
                    AssessmentType[t] for t in request.assessment_types if t in
                    AssessmentType.__members__],
                total_account_roles=24,  # Simulated
                total_database_roles=8,
                total_user_assignments=87,
                total_findings=2,
            )

            # Validate assessment
            errors = MigrationValidator.validate_assessment(assessment)
            if errors:
                return AssessEnvironmentResponse(
                    success=False,
                    error_message=" | ".join(errors)
                )

            # Save assessment to plan
            plan.assessment_result = assessment
            plan.status = MigrationStatus.ASSESSMENT

            update_result = self.service.update_plan(plan)
            if update_result.is_success():
                return AssessEnvironmentResponse(
                    success=True,
                    assessment_id=assessment.assessment_id,
                    total_findings=assessment.total_findings
                )
            else:
                return AssessEnvironmentResponse(
                    success=False,
                    error_message=" | ".join(update_result.errors or [])
                )

        except AppError as e:
            return AssessEnvironmentResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )


class ImportAndNormalizeUseCase:
    """Use case for importing and normalizing roles"""

    def __init__(self, migration_service: MigrationService) -> None:
        """Initialize the component."""
        self.service = migration_service

    def execute(self, request: ImportAndNormalizeRequest) -> ImportAndNormalizeResponse:
        """Execute import and normalization"""
        try:
            result = self.service.get_plan(request.plan_id)
            if not result.is_success():
                return ImportAndNormalizeResponse(
                    success=False,
                    error_message=" | ".join(result.errors or [])
                )

            plan = result.data
            assert plan is not None

            # Create normalization result
            normalization = NormalizationResult(
                import_id=str(uuid4()),
                migration_plan_id=request.plan_id,
                total_roles=24,
                successfully_mapped=23,
                conflicts_resolved=1 if request.override_conflicts else 0,
            )

            # Validate normalization
            errors = normalization.validate()
            if errors:
                return ImportAndNormalizeResponse(
                    success=False,
                    error_message=" | ".join(errors)
                )

            # Save normalization to plan
            plan.normalization_result = normalization
            plan.status = MigrationStatus.PLANNING

            update_result = self.service.update_plan(plan)
            if update_result.is_success():
                return ImportAndNormalizeResponse(
                    success=True,
                    import_id=normalization.import_id,
                    total_roles=normalization.total_roles,
                    successfully_mapped=normalization.successfully_mapped,
                    conflicts_resolved=normalization.conflicts_resolved
                )
            else:
                return ImportAndNormalizeResponse(
                    success=False,
                    error_message=" | ".join(update_result.errors or [])
                )

        except AppError as e:
            return ImportAndNormalizeResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )


class ExecuteMigrationUseCase:
    """Use case for executing migration phase"""

    def __init__(self, migration_service: MigrationService) -> None:
        """Initialize the component."""
        self.service = migration_service

    def execute(self, request: ExecuteMigrationRequest) -> ExecuteMigrationResponse:
        """Execute migration phase"""
        try:
            # Check if phase can be executed
            can_execute_result = self.service.can_execute_phase(
                request.plan_id, request.phase_number
            )
            if not can_execute_result.is_success():
                return ExecuteMigrationResponse(
                    success=False,
                    error_message=" | ".join(can_execute_result.errors or [])
                )

            can_execute = can_execute_result.data
            if not can_execute:
                return ExecuteMigrationResponse(
                    success=False,
                    error_message=f"Phase {request.phase_number} cannot be executed at this time"
                )

            # Get plan and phase
            plan_result = self.service.get_plan(request.plan_id)
            plan = plan_result.data
            assert plan is not None

            phase = plan.get_phase_by_number(request.phase_number)
            if not phase:
                return ExecuteMigrationResponse(
                    success=False,
                    error_message=f"Phase {request.phase_number} not found"
                )

            # Update phase status
            phase.status = PhaseStatus.COMPLETED
            phase.rollback_point = str(uuid4())
            phase.end_date = datetime.now(timezone.utc)

            # Update plan status
            if plan.completion_percentage() == 100:
                plan.status = MigrationStatus.COMPLETED
            else:
                plan.status = MigrationStatus.EXECUTING

            update_result = self.service.update_plan(plan)
            if update_result.is_success():
                return ExecuteMigrationResponse(
                    success=True,
                    phase_id=phase.phase_id,
                    rollback_point=phase.rollback_point
                )
            else:
                return ExecuteMigrationResponse(
                    success=False,
                    error_message=" | ".join(update_result.errors or [])
                )

        except AppError as e:
            return ExecuteMigrationResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )


class ValidateMigrationUseCase:
    """Use case for validating migration"""

    def __init__(self, migration_service: MigrationService) -> None:
        """Initialize the component."""
        self.service = migration_service

    def execute(self, request: ValidateMigrationRequest) -> ValidateMigrationResponse:
        """Execute post-migration validation"""
        try:
            plan_result = self.service.get_plan(request.plan_id)
            if not plan_result.is_success():
                return ValidateMigrationResponse(
                    success=False,
                    error_message=" | ".join(plan_result.errors or [])
                )

            plan = plan_result.data
            assert plan is not None
            validation_results: List[ValidationResult] = []

            # Create validation results for each check type
            for check_type in request.check_types:
                if check_type in ValidationCheckType.__members__:
                    validation = ValidationResult(
                        validation_id=str(uuid4()),
                        migration_plan_id=request.plan_id,
                        check_type=ValidationCheckType[check_type],
                        passed=True,  # Simulated
                    )
                    validation_results.append(validation)

            # Add validation results to plan
            for validation in validation_results:
                add_result = self.service.add_validation_result(request.plan_id, validation)
                if not add_result.is_success():
                    return ValidateMigrationResponse(
                        success=False,
                        error_message=" | ".join(add_result.errors or [])
                    )

            # Get summary
            summary_result = self.service.get_validation_summary(request.plan_id)
            if summary_result.is_success():
                summary = summary_result.data
                assert summary is not None
                plan.status = MigrationStatus.VALIDATING
                self.service.update_plan(plan)

                return ValidateMigrationResponse(
                    success=True,
                    validation_count=summary["total_checks"],
                    passed_count=summary["passed"],
                    failed_count=summary["failed"]
                )
            else:
                return ValidateMigrationResponse(
                    success=False,
                    error_message=" | ".join(summary_result.errors or [])
                )

        except AppError as e:
            return ValidateMigrationResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )

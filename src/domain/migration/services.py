"""Migration Service - Orchestrates all migration workflows"""

from typing import Any, Dict, List, Optional
from src.domain.migration.models import (
    MigrationPlan, MigrationPhase, ValidationResult
)
from src.domain.migration.validators import MigrationValidator
from src.domain.core.contracts import Result
from src.domain.migration.contracts import (
    MigrationRepository, MigrationValidator as MigrationValidatorContract
)
from src.domain.core.contracts import AuditLogger
from src.domain.core.exceptions import AppError


class MigrationService:
    """Service orchestrating migration workflows"""

    def __init__(
        self,
        plan_repository: MigrationRepository,
        validator: MigrationValidatorContract,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.plan_repo = plan_repository
        self.validator = validator
        self.audit_logger = audit_logger

    # =========================================================================
    # PLAN MANAGEMENT
    # =========================================================================

    def create_plan(self, plan: MigrationPlan) -> Result[MigrationPlan]:
        """Create new migration plan"""
        try:
            # Validate plan
            errors = MigrationValidator.validate_plan(plan)
            if errors:
                return Result.fail(errors)

            # Save to repository
            self.plan_repo.save(plan)

            # Log action
            self.audit_logger.log(
                action="MIGRATION_PLAN_CREATED",
                details={"message": f"Plan {plan.plan_name} ({plan.plan_id}) created"},
                user=plan.created_by or "SYSTEM"
            )

            return Result.ok(plan)

        except AppError as e:
            return Result.fail([f"Failed to create plan: {str(e)}"])

    def get_plan(self, plan_id: str) -> Result[Optional[MigrationPlan]]:
        """Retrieve migration plan"""
        try:
            plan = self.plan_repo.find_by_id(plan_id)
            if plan:
                return Result.ok(plan)
            return Result.fail([f"Plan {plan_id} not found"])
        except AppError as e:
            return Result.fail([f"Failed to retrieve plan: {str(e)}"])

    def list_plans(self) -> Result[List[MigrationPlan]]:
        """List all migration plans"""
        try:
            plans = self.plan_repo.find_all()
            return Result.ok(plans)
        except AppError as e:
            return Result.fail([f"Failed to list plans: {str(e)}"])

    def update_plan(self, plan: MigrationPlan) -> Result[MigrationPlan]:
        """Update existing migration plan"""
        try:
            # Validate plan
            errors = MigrationValidator.validate_plan(plan)
            if errors:
                return Result.fail(errors)

            # Save to repository
            self.plan_repo.save(plan)

            # Log action
            self.audit_logger.log(
                action="MIGRATION_PLAN_UPDATED",
                details={"message": f"Plan {plan.plan_name} ({plan.plan_id}) updated"},
                user=plan.updated_by or "SYSTEM"
            )

            return Result.ok(plan)

        except AppError as e:
            return Result.fail([f"Failed to update plan: {str(e)}"])

    # =========================================================================
    # PHASE MANAGEMENT
    # =========================================================================

    def get_phase(self, plan_id: str, phase_number: int) -> Result[Optional[MigrationPhase]]:
        """Get specific phase from plan"""
        try:
            result = self.get_plan(plan_id)
            if not result.is_success():
                return Result.fail(result.errors or [])

            plan = result.data
            if not plan:
                return Result.fail([f"Plan {plan_id} not found"])
            phase = plan.get_phase_by_number(phase_number)

            if phase:
                return Result.ok(phase)
            return Result.fail([f"Phase {phase_number} not found in plan {plan_id}"])

        except AppError as e:
            return Result.fail([f"Failed to get phase: {str(e)}"])

    def can_execute_phase(self, plan_id: str, phase_number: int) -> Result[bool]:
        """Check if phase can be executed"""
        try:
            result = self.get_plan(plan_id)
            if not result.is_success():
                return Result.fail(result.errors or [])

            plan = result.data
            if not plan:
                return Result.fail([f"Plan {plan_id} not found"])
            can_execute = plan.can_execute_phase(phase_number)

            return Result.ok(can_execute)

        except AppError as e:
            return Result.fail([f"Failed to check phase execution: {str(e)}"])

    # =========================================================================
    # VALIDATION
    # =========================================================================

    def add_validation_result(
        self, plan_id: str, validation: ValidationResult
    ) -> Result[MigrationPlan]:
        """Add validation result to plan"""
        try:
            result = self.get_plan(plan_id)
            if not result.is_success():
                return Result.fail(result.errors or [])

            plan = result.data
            if not plan:
                return Result.fail([f"Plan {plan_id} not found"])
            plan.validation_results.append(validation)

            return self.update_plan(plan)

        except AppError as e:
            return Result.fail([f"Failed to add validation result: {str(e)}"])

    def get_validation_summary(self, plan_id: str) -> Result[Dict[str, int]]:
        """Get validation summary for plan"""
        try:
            result = self.get_plan(plan_id)
            if not result.is_success():
                return Result.fail(result.errors or [])

            plan = result.data
            if not plan:
                return Result.fail([f"Plan {plan_id} not found"])
            total = len(plan.validation_results)
            passed = sum(1 for v in plan.validation_results if v.passed)
            failed = total - passed

            summary = {
                "total_checks": total,
                "passed": passed,
                "failed": failed,
                "success_rate": (passed / total * 100) if total > 0 else 0,
                "validation_results": plan.validation_results
            }

            return Result.ok(summary)

        except AppError as e:
            return Result.fail([f"Failed to get validation summary: {str(e)}"])

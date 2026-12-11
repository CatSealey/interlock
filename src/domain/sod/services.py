"""SoD Service - Orchestrates all SoD workflows"""

from typing import Any, Dict, List, Optional, Set
from uuid import uuid4
from src.domain.sod.models import SoDConstraintDefinition, SoDViolation
from src.domain.core.contracts import Result
from src.domain.sod.contracts import (
    SoDConstraintRepository,
    SoDViolationRepository,
    SoDValidator,
    SoDConstraintDTO,
    SoDViolationDTO,
    SoDScanResultDTO,
)
from src.domain.core.contracts import AuditLogger
from src.domain.core.exceptions import AppError


class SoDService:
    """Service orchestrating SoD constraint and violation workflows"""

    def __init__(
        self,
        constraint_repository: SoDConstraintRepository,
        violation_repository: SoDViolationRepository,
        validator: SoDValidator,
        audit_logger: AuditLogger,
        binding_repository: Optional[Any] = None,
        role_hierarchy_gateway: Optional[Any] = None,
    ) -> None:
        """Initialize the component.

        ``binding_repository`` (who holds which role) and
        ``role_hierarchy_gateway`` (parent -> inherited roles) are only needed
        by :meth:`scan_violations`; without them a scan fails explicitly.
        """
        self.binding_repo = binding_repository
        self.hierarchy_gateway = role_hierarchy_gateway
        self.constraint_repo = constraint_repository
        self.violation_repo = violation_repository
        self.validator = validator
        self.audit_logger = audit_logger

    # =========================================================================
    # CONSTRAINT MANAGEMENT
    # =========================================================================

    def create_constraint(self, constraint_dto: SoDConstraintDTO) -> Result[SoDConstraintDTO]:
        """Create new SoD constraint"""
        try:
            constraint = SoDConstraintDefinition(
                constraint_name=constraint_dto.constraint_name,
                constraint_type=constraint_dto.constraint_type,
                role_or_function_a=constraint_dto.role_or_function_a,
                role_or_function_b=constraint_dto.role_or_function_b,
                description=constraint_dto.description,
                severity=constraint_dto.severity,
                enforced_on=constraint_dto.enforced_on,
            )

            errors = self.validator.validate_constraint(constraint)
            if errors:
                self.audit_logger.log_failure(
                    action="create_constraint",
                    resource=constraint.constraint_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            saved = self.constraint_repo.save(constraint_dto)

            self.audit_logger.log_success(
                action="create_constraint",
                resource=saved.constraint_name,
                details={"message": f"{saved.constraint_type} constraint"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="create_constraint",
                resource=constraint_dto.constraint_name,
                reason=str(e),
            )
            return Result.fail([f"Error creating constraint: {str(e)}"])

    def update_constraint(self, constraint_dto: SoDConstraintDTO) -> Result[SoDConstraintDTO]:
        """Update existing SoD constraint"""
        try:
            constraint = SoDConstraintDefinition(
                constraint_name=constraint_dto.constraint_name,
                constraint_type=constraint_dto.constraint_type,
                role_or_function_a=constraint_dto.role_or_function_a,
                role_or_function_b=constraint_dto.role_or_function_b,
                description=constraint_dto.description,
                severity=constraint_dto.severity,
                enforced_on=constraint_dto.enforced_on,
            )

            errors = self.validator.validate_constraint(constraint)
            if errors:
                self.audit_logger.log_failure(
                    action="update_constraint",
                    resource=constraint.constraint_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            saved = self.constraint_repo.save(constraint_dto)

            self.audit_logger.log_success(
                action="update_constraint",
                resource=saved.constraint_name,
                details={"message": "Constraint updated"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="update_constraint",
                resource=constraint_dto.constraint_name,
                reason=str(e),
            )
            return Result.fail([f"Error updating constraint: {str(e)}"])

    def get_all_constraints(self) -> Result[List[SoDConstraintDTO]]:
        """Get all SoD constraints"""
        try:
            constraints = self.constraint_repo.find_all()
            return Result.ok(constraints)
        except AppError as e:
            return Result.fail([f"Error retrieving constraints: {str(e)}"])

    def get_constraint(self, constraint_name: str) -> Result[Optional[SoDConstraintDTO]]:
        """Get constraint by name"""
        try:
            constraint = self.constraint_repo.find_by_id(constraint_name)
            return Result.ok(constraint)
        except AppError as e:
            return Result.fail([f"Error retrieving constraint: {str(e)}"])

    def get_constraints_by_severity(self, severity: str) -> Result[List[SoDConstraintDTO]]:
        """Get constraints by severity level"""
        try:
            constraints = self.constraint_repo.find_by_severity(severity)
            return Result.ok(constraints)
        except AppError as e:
            return Result.fail([f"Error retrieving constraints: {str(e)}"])

    def delete_constraint(self, constraint_name: str) -> Result[None]:
        """Delete constraint"""
        try:
            deleted = self.constraint_repo.delete(constraint_name)
            if deleted:
                self.audit_logger.log_success(
                    action="delete_constraint",
                    resource=constraint_name,
                    details={"message": "Constraint deleted"},
                )
                return Result.ok(None)
            else:
                return Result.fail([f"Constraint '{constraint_name}' not found"])
        except AppError as e:
            self.audit_logger.log_failure(
                action="delete_constraint",
                resource=constraint_name,
                reason=str(e),
            )
            return Result.fail([f"Error deleting constraint: {str(e)}"])

    # =========================================================================
    # VIOLATION MANAGEMENT
    # =========================================================================

    def report_violation(self, violation_dto: SoDViolationDTO) -> Result[SoDViolationDTO]:
        """Report SoD violation"""
        try:
            violation_id = violation_dto.violation_id or str(uuid4())

            # Validate the domain model, not the DTO. The validator delegates to
            # SoDViolation.validate(), which a DTO does not have — passing the
            # DTO straight through made every report fail. create_constraint
            # already converts first; this now matches.
            violation = SoDViolation(
                violation_id=violation_id,
                constraint_name=violation_dto.constraint_name,
                user_or_role=violation_dto.user_or_role,
                violation_type=violation_dto.violation_type,
                role_a=violation_dto.role_a,
                role_b=violation_dto.role_b,
                severity=violation_dto.severity,
                is_resolved=violation_dto.is_resolved,
                resolution_notes=violation_dto.resolution_notes,
            )

            errors = self.validator.validate_violation(violation)
            if errors:
                self.audit_logger.log_failure(
                    action="report_violation",
                    resource=violation_id,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            # Update DTO with generated ID
            saved_dto = SoDViolationDTO(
                violation_id=violation_id,
                constraint_name=violation_dto.constraint_name,
                user_or_role=violation_dto.user_or_role,
                violation_type=violation_dto.violation_type,
                role_a=violation_dto.role_a,
                role_b=violation_dto.role_b,
                severity=violation_dto.severity,
            )

            saved = self.violation_repo.save(saved_dto)

            self.audit_logger.log_success(
                action="report_violation",
                resource=violation_id,
                details={"message": f"Violation for {violation_dto.user_or_role}"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="report_violation",
                resource=violation_dto.violation_id or "unknown",
                reason=str(e),
            )
            return Result.fail([f"Error reporting violation: {str(e)}"])

    def resolve_violation(self, violation_id: str, notes: str = "") -> Result[None]:
        """Mark violation as resolved"""
        try:
            violation = None
            for v in self.violation_repo.find_all():
                if v.violation_id == violation_id:
                    violation = v
                    break

            if not violation:
                return Result.fail([f"Violation '{violation_id}' not found"])

            # Update with resolved status
            resolved_dto = SoDViolationDTO(
                violation_id=violation.violation_id,
                constraint_name=violation.constraint_name,
                user_or_role=violation.user_or_role,
                violation_type=violation.violation_type,
                role_a=violation.role_a,
                role_b=violation.role_b,
                severity=violation.severity,
                is_resolved=True,
                resolution_notes=notes,
            )

            self.violation_repo.save(resolved_dto)

            self.audit_logger.log_success(
                action="resolve_violation",
                resource=violation_id,
                details={"message": notes or "Violation resolved"},
            )

            return Result.ok(None)

        except AppError as e:
            self.audit_logger.log_failure(
                action="resolve_violation",
                resource=violation_id,
                reason=str(e),
            )
            return Result.fail([f"Error resolving violation: {str(e)}"])

    def get_all_violations(self) -> Result[List[SoDViolationDTO]]:
        """Get all violations"""
        try:
            violations = self.violation_repo.find_all()
            return Result.ok(violations)
        except AppError as e:
            return Result.fail([f"Error retrieving violations: {str(e)}"])

    def get_unresolved_violations(self) -> Result[List[SoDViolationDTO]]:
        """Get unresolved violations"""
        try:
            violations = self.violation_repo.find_unresolved()
            return Result.ok(violations)
        except AppError as e:
            return Result.fail([f"Error retrieving violations: {str(e)}"])

    def get_violations_by_constraint(
        self, constraint_name: str
    ) -> Result[List[SoDViolationDTO]]:
        """Get violations for a constraint"""
        try:
            violations = self.violation_repo.find_by_constraint(constraint_name)
            return Result.ok(violations)
        except AppError as e:
            return Result.fail([f"Error retrieving violations: {str(e)}"])

    # =========================================================================
    # VIOLATION SCAN
    # =========================================================================

    def scan_violations(self) -> Result[SoDScanResultDTO]:
        """Detect users holding both roles of an enabled constraint.

        A user holds a role directly (a USER role binding) or indirectly via
        role inheritance; the effective set is computed with the same
        cycle-safe expansion role-assignment screening uses. New violations go
        through :meth:`report_violation`; a user+constraint pair that already
        has an open (unresolved) violation is not reported again.

        Never reports "all clear" when the data cannot be read: any failure to
        read constraints, bindings or the hierarchy returns a failed Result.
        """
        # Imported here: the user domain imports the sod contracts.
        from src.domain.user.role_assignment_service import expand_roles

        if self.binding_repo is None or self.hierarchy_gateway is None:
            return Result.fail(
                ["Role and grant data is not available: no database connection is "
                 "configured, so no scan was performed"]
            )
        try:
            constraints = [c for c in self.constraint_repo.find_all() if c.is_enabled]
            bindings = self.binding_repo.find_all()
            hierarchy_raw = self.hierarchy_gateway.get_actual_role_hierarchy() or {}
            open_violations = self.violation_repo.find_unresolved()
        except AppError as e:
            return Result.fail([f"Cannot read role and grant data: {e}"])

        hierarchy: Dict[str, List[str]] = {
            str(parent).upper(): [str(c).upper() for c in children]
            for parent, children in hierarchy_raw.items()
        }
        direct: Dict[str, List[str]] = {}
        for b in bindings:
            if (b.grantee_type or "").upper() != "USER":
                continue
            direct.setdefault(b.grantee_name, []).append(b.role_name.upper())

        open_keys: Set[tuple] = {
            (v.user_or_role.upper(), v.constraint_name) for v in open_violations
        }
        warnings: List[str] = []
        if not hierarchy:
            warnings.append(
                "No role hierarchy was returned; only directly granted roles "
                "were evaluated (inherited conflicts may be missed)"
            )

        new_violations: List[SoDViolationDTO] = []
        already_open = 0
        for user in sorted(direct):
            effective = expand_roles(direct[user], hierarchy)
            for c in constraints:
                a = c.role_or_function_a.upper()
                b = c.role_or_function_b.upper()
                if a not in effective or b not in effective:
                    continue
                key = (user.upper(), c.constraint_name)
                if key in open_keys:
                    already_open += 1
                    continue
                reported = self.report_violation(
                    SoDViolationDTO(
                        violation_id=str(uuid4()),
                        constraint_name=c.constraint_name,
                        user_or_role=user,
                        violation_type="USER",
                        role_a=c.role_or_function_a,
                        role_b=c.role_or_function_b,
                        severity=c.severity,
                    )
                )
                if not reported.success or reported.value is None:
                    return Result.fail(
                        (reported.errors or ["Could not record violation"])
                    )
                open_keys.add(key)
                new_violations.append(reported.value)

        return Result.ok(
            SoDScanResultDTO(
                constraints_scanned=len(constraints),
                users_evaluated=len(direct),
                new_violations=new_violations,
                already_open=already_open,
                hierarchy_available=bool(hierarchy),
                warnings=warnings or None,
            )
        )

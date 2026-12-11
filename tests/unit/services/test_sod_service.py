"""Unit tests for SoD service"""

from typing import Any, Dict, List, Optional

import pytest
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator
from src.domain.sod.contracts import SoDConstraintDTO, SoDViolationDTO


class MockSoDConstraintRepository:
    """Mock constraint repository for testing"""

    def __init__(self) -> None:
        self.constraints: dict[str, SoDConstraintDTO] = {}

    def save(self, entity: SoDConstraintDTO) -> SoDConstraintDTO:
        """Save the constraint entity."""
        self.constraints[entity.constraint_name] = entity
        return entity

    def find_all(self) -> List[SoDConstraintDTO]:
        """Return all constraint entities."""
        return list(self.constraints.values())

    def find_by_id(self, entity_id: str) -> Optional[SoDConstraintDTO]:
        """Find a constraint entity by its ID."""
        return self.constraints.get(entity_id)

    def find_by_severity(self, severity: str) -> List[SoDConstraintDTO]:
        """Find all constraint entities with the given severity."""
        return [c for c in self.constraints.values() if c.severity == severity]

    def delete(self, entity_id: str) -> bool:
        """Delete a constraint entity by its ID."""
        if entity_id in self.constraints:
            del self.constraints[entity_id]
            return True
        return False


class MockSoDViolationRepository:
    """Mock violation repository for testing"""

    def __init__(self) -> None:
        self.violations: dict[str, SoDViolationDTO] = {}

    def save(self, entity: SoDViolationDTO) -> SoDViolationDTO:
        """Save the violation entity."""
        self.violations[entity.violation_id] = entity
        return entity

    def find_all(self) -> List[SoDViolationDTO]:
        """Return all violation entities."""
        return list(self.violations.values())

    def find_by_constraint(self, constraint_name: str) -> List[SoDViolationDTO]:
        """Find all violation entities for the given constraint."""
        return [v for v in self.violations.values() if v.constraint_name == constraint_name]

    def find_unresolved(self) -> List[SoDViolationDTO]:
        """Find all unresolved violation entities."""
        return [v for v in self.violations.values() if not v.is_resolved]

    def delete(self, entity_id: str) -> bool:
        """Delete a violation entity by its ID."""
        if entity_id in self.violations:
            del self.violations[entity_id]
            return True
        return False


class MockAuditLogger:
    """Mock audit logger"""

    def __init__(self) -> None:
        self._logs: list[dict[str, Any]] = []

    def log(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log an audit event."""
        del kwargs
        self._logs.append({
            "action": action,
            "target": target,
            "details": details,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "resource": resource,
            "reason": reason,
        })

    def log_success(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        resource: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log a successful audit event."""
        del kwargs
        self._logs.append(
            {"event": "success", "action": action, "target": target,
             "details": details, "resource": resource})

    def log_failure(
        self,
        action: str,
        target: Optional[str] = None,
        errors: Optional[List[str]] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log a failed audit event."""
        del kwargs
        self._logs.append(
            {"event": "failure", "action": action, "target": target,
             "errors": errors, "resource": resource, "reason": reason})

    def get_recent(self, limit: int = 100) -> list[dict[str, Any]]:
        """Get the most recent audit logs, up to the specified limit."""
        return self._logs[-limit:]


@pytest.fixture
def sod_service() -> SoDService:
    """Create SoD service with mocks"""
    return SoDService(
        constraint_repository=MockSoDConstraintRepository(),
        violation_repository=MockSoDViolationRepository(),
        validator=SoDValidator(),
        audit_logger=MockAuditLogger(),
    )


class TestSoDService:
    """Tests for SoDService"""

    def test_create_constraint_success(self, sod_service: SoDService) -> None:
        """Test creating constraint"""
        constraint_dto = SoDConstraintDTO(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        result = sod_service.create_constraint(constraint_dto)

        assert result.is_success()
        assert result.value is not None
        assert result.value.constraint_name == "CANNOT_BOTH_APPROVE_AND_EXECUTE"

    def test_create_invalid_constraint_fails(self, sod_service: SoDService) -> None:
        """Test creating invalid constraint fails"""
        constraint_dto = SoDConstraintDTO(
            constraint_name="",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        result = sod_service.create_constraint(constraint_dto)

        assert not result.is_success()
        assert result.errors

    def test_get_all_constraints(self, sod_service: SoDService) -> None:
        """Test retrieving all constraints"""
        c1 = SoDConstraintDTO(
            constraint_name="CONSTRAINT_1",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="ROLE_A",
            role_or_function_b="ROLE_B",
        )
        c2 = SoDConstraintDTO(
            constraint_name="CONSTRAINT_2",
            constraint_type="TEMPORAL",
            role_or_function_a="ROLE_C",
            role_or_function_b="ROLE_D",
        )

        sod_service.create_constraint(c1)
        sod_service.create_constraint(c2)

        result = sod_service.get_all_constraints()

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) == 2

    def test_get_constraints_by_severity(self, sod_service: SoDService) -> None:
        """Test getting constraints by severity"""
        constraint_dto = SoDConstraintDTO(
            constraint_name="CRITICAL_CONSTRAINT",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
            severity="CRITICAL",
        )

        sod_service.create_constraint(constraint_dto)

        result = sod_service.get_constraints_by_severity("CRITICAL")

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) == 1

    def test_report_violation_success(self, sod_service: SoDService) -> None:
        """Test reporting violation"""
        violation_dto = SoDViolationDTO(
            violation_id="",
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        result = sod_service.report_violation(violation_dto)

        assert result.is_success()
        assert result.value is not None
        assert result.value.user_or_role == "john@company.com"

    def test_get_unresolved_violations(self, sod_service: SoDService) -> None:
        """Test getting unresolved violations"""
        violation_dto = SoDViolationDTO(
            violation_id="vio_1",
            constraint_name="CONSTRAINT_1",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        sod_service.report_violation(violation_dto)

        result = sod_service.get_unresolved_violations()

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) == 1

    def test_resolve_violation(self, sod_service: SoDService) -> None:
        """Test resolving violation"""
        violation_dto = SoDViolationDTO(
            violation_id="vio_123",
            constraint_name="CONSTRAINT_1",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        sod_service.report_violation(violation_dto)
        result = sod_service.resolve_violation("vio_123", "Removed EXECUTOR role")

        assert result.is_success()

    def test_audit_logging(self, sod_service: SoDService) -> None:
        """Test audit logging"""
        constraint_dto = SoDConstraintDTO(
            constraint_name="TEST_CONSTRAINT",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        sod_service.create_constraint(constraint_dto)
        logs = sod_service.audit_logger.get_recent()

        assert len(logs) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

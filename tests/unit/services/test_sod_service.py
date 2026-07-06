"""Unit tests for SoD service"""

import pytest
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO


class MockSoDConstraintRepository:
    """Mock constraint repository for testing"""

    def __init__(self):
        self.constraints = {}

    def save(self, constraint: SoDConstraintDTO) -> SoDConstraintDTO:
        self.constraints[constraint.constraint_name] = constraint
        return constraint

    def find_all(self):
        return list(self.constraints.values())

    def find_by_id(self, constraint_name: str):
        return self.constraints.get(constraint_name)

    def find_by_severity(self, severity: str):
        return [c for c in self.constraints.values() if c.severity == severity]

    def delete(self, constraint_name: str):
        if constraint_name in self.constraints:
            del self.constraints[constraint_name]
            return True
        return False


class MockSoDViolationRepository:
    """Mock violation repository for testing"""

    def __init__(self):
        self.violations = {}

    def save(self, violation: SoDViolationDTO) -> SoDViolationDTO:
        self.violations[violation.violation_id] = violation
        return violation

    def find_all(self):
        return list(self.violations.values())

    def find_by_constraint(self, constraint_name: str):
        return [v for v in self.violations.values() if v.constraint_name == constraint_name]

    def find_unresolved(self):
        return [v for v in self.violations.values() if not v.is_resolved]

    def delete(self, violation_id: str):
        if violation_id in self.violations:
            del self.violations[violation_id]
            return True
        return False


class MockAuditLogger:
    """Mock audit logger"""

    def __init__(self):
        self.logs = []

    def log_success(self, action: str, resource: str, details: str = None):
        self.logs.append(("success", action, resource))

    def log_failure(self, action: str, resource: str, reason: str = None):
        self.logs.append(("failure", action, resource))


@pytest.fixture
def sod_service():
    """Create SoD service with mocks"""
    return SoDService(
        constraint_repository=MockSoDConstraintRepository(),
        violation_repository=MockSoDViolationRepository(),
        validator=SoDValidator(),
        audit_logger=MockAuditLogger(),
    )


class TestSoDService:
    """Tests for SoDService"""

    def test_create_constraint_success(self, sod_service):
        """Test creating constraint"""
        constraint_dto = SoDConstraintDTO(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        result = sod_service.create_constraint(constraint_dto)

        assert result.is_success()
        assert result.value.constraint_name == "CANNOT_BOTH_APPROVE_AND_EXECUTE"

    def test_create_invalid_constraint_fails(self, sod_service):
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

    def test_get_all_constraints(self, sod_service):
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
        assert len(result.value) == 2

    def test_get_constraints_by_severity(self, sod_service):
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
        assert len(result.value) == 1

    def test_report_violation_success(self, sod_service):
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
        assert result.value.user_or_role == "john@company.com"

    def test_get_unresolved_violations(self, sod_service):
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
        assert len(result.value) == 1

    def test_resolve_violation(self, sod_service):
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

    def test_audit_logging(self, sod_service):
        """Test audit logging"""
        constraint_dto = SoDConstraintDTO(
            constraint_name="TEST_CONSTRAINT",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        sod_service.create_constraint(constraint_dto)
        logs = sod_service.audit_logger.logs

        assert len(logs) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

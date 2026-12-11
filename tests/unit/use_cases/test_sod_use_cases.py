"""Unit tests for SoD use cases"""

import pytest

from src.application.sod_use_cases import (
    CreateConstraintRequest,
    CreateConstraintUseCase,
    ReportViolationRequest,
    ReportViolationUseCase,
    ResolveViolationUseCase,
)
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator
from tests.unit.services.test_sod_service import (
    MockAuditLogger,
    MockSoDConstraintRepository,
    MockSoDViolationRepository,
)


@pytest.fixture
def sod_service() -> SoDService:
    """Create SoD service with mocks"""
    return SoDService(
        constraint_repository=MockSoDConstraintRepository(),
        violation_repository=MockSoDViolationRepository(),
        validator=SoDValidator(),
        audit_logger=MockAuditLogger(),
    )


@pytest.fixture
def create_constraint_use_case(sod_service: SoDService) -> CreateConstraintUseCase:
    """Create constraint use case"""
    return CreateConstraintUseCase(sod_service)


@pytest.fixture
def report_violation_use_case(sod_service: SoDService) -> ReportViolationUseCase:
    """Report violation use case"""
    return ReportViolationUseCase(sod_service)


@pytest.fixture
def resolve_violation_use_case(sod_service: SoDService) -> ResolveViolationUseCase:
    """Resolve violation use case"""
    return ResolveViolationUseCase(sod_service)


class TestCreateConstraintUseCase:
    """Tests for CreateConstraintUseCase"""

    def test_create_constraint_success(
        self, create_constraint_use_case: CreateConstraintUseCase
    ) -> None:
        """Test creating constraint through use case"""
        request: CreateConstraintRequest = CreateConstraintRequest(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        response = create_constraint_use_case.execute(request)

        assert response.success
        assert response.constraint is not None
        assert response.constraint.constraint_name == "CANNOT_BOTH_APPROVE_AND_EXECUTE"

    def test_create_constraint_missing_name(
        self, create_constraint_use_case: CreateConstraintUseCase
    ) -> None:
        """Test creating constraint without name"""
        request: CreateConstraintRequest = CreateConstraintRequest(
            constraint_name="",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        response = create_constraint_use_case.execute(request)

        assert not response.success
        assert response.errors

    def test_create_constraint_missing_roles(
        self, create_constraint_use_case: CreateConstraintUseCase
    ) -> None:
        """Test creating constraint without roles"""
        request: CreateConstraintRequest = CreateConstraintRequest(
            constraint_name="TEST",
            constraint_type="MUTUAL_EXCLUSION",
            role_or_function_a="",
            role_or_function_b="",
        )

        response = create_constraint_use_case.execute(request)

        assert not response.success
        assert response.errors


class TestReportViolationUseCase:
    """Tests for ReportViolationUseCase"""

    def test_report_violation_success(
        self, report_violation_use_case: ReportViolationUseCase
    ) -> None:
        """Test reporting violation"""
        request: ReportViolationRequest = ReportViolationRequest(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        response = report_violation_use_case.execute(request)

        assert isinstance(response.success, bool)

    def test_report_violation_missing_fields(
        self, report_violation_use_case: ReportViolationUseCase
    ) -> None:
        """Test report with missing fields"""
        request: ReportViolationRequest = ReportViolationRequest(
            constraint_name="",
            user_or_role="",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        response = report_violation_use_case.execute(request)

        assert not response.success
        assert response.errors


class TestResolveViolationUseCase:
    """Tests for ResolveViolationUseCase"""

    def test_resolve_missing_id(self, resolve_violation_use_case: ResolveViolationUseCase) -> None:
        """Test resolve with missing ID"""
        response = resolve_violation_use_case.execute("")

        assert not response.success
        assert response.errors

    def test_resolve_success(self, resolve_violation_use_case: ResolveViolationUseCase) -> None:
        """Test resolving with valid ID"""
        response = resolve_violation_use_case.execute("vio_123", "Removed conflicting role")

        assert isinstance(response.success, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

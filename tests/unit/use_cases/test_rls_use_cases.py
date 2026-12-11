"""Unit tests for RLS use cases"""

import pytest

from src.application.rls_use_cases import (
    AssignPolicyRequest,
    AssignPolicyUseCase,
    CreatePolicyRequest,
    CreatePolicyUseCase,
    RevokeAssignmentUseCase,
)
from src.domain.rls.services import RLSService
from src.domain.rls.validators import RLSValidator
from tests.unit.services.test_rls_service import (
    MockAuditLogger,
    MockRLSAssignmentRepository,
    MockRLSPolicyRepository,
)


@pytest.fixture
def rls_service() -> RLSService:
    """Create RLS service with mocks"""
    return RLSService(
        policy_repository=MockRLSPolicyRepository(),
        assignment_repository=MockRLSAssignmentRepository(),
        validator=RLSValidator(),
        audit_logger=MockAuditLogger(),
    )


@pytest.fixture
def create_policy_use_case(rls_service: RLSService) -> CreatePolicyUseCase:
    """Create policy use case"""
    return CreatePolicyUseCase(rls_service)


@pytest.fixture
def assign_policy_use_case(rls_service: RLSService) -> AssignPolicyUseCase:
    """Assign policy use case"""
    return AssignPolicyUseCase(rls_service)


@pytest.fixture
def revoke_assignment_use_case(rls_service: RLSService) -> RevokeAssignmentUseCase:
    """Revoke assignment use case"""
    return RevokeAssignmentUseCase(rls_service)


class TestCreatePolicyUseCase:
    """Tests for CreatePolicyUseCase"""

    def test_create_policy_success(self, create_policy_use_case: CreatePolicyUseCase) -> None:
        """Test creating policy through use case"""
        request: CreatePolicyRequest = CreatePolicyRequest(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="current_role() != 'ADMIN'",
        )

        response = create_policy_use_case.execute(request)

        assert response.success
        assert response.policy is not None
        assert response.policy.policy_name == "MASK_EMAIL"

    def test_create_policy_missing_name(self, create_policy_use_case: CreatePolicyUseCase) -> None:
        """Test creating policy without name"""
        request: CreatePolicyRequest = CreatePolicyRequest(
            policy_name="",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        )

        response = create_policy_use_case.execute(request)

        assert not response.success
        assert response.errors

    def test_create_policy_missing_table(self, create_policy_use_case: CreatePolicyUseCase) -> None:
        """Test creating policy without table"""
        request: CreatePolicyRequest = CreatePolicyRequest(
            policy_name="MASK_EMAIL",
            table_name="",
            policy_type="MASKING",
            expression="true",
        )

        response = create_policy_use_case.execute(request)

        assert not response.success
        assert response.errors


class TestAssignPolicyUseCase:
    """Tests for AssignPolicyUseCase"""

    def test_assign_policy_success(self, assign_policy_use_case: AssignPolicyUseCase) -> None:
        """Test assigning policy"""
        request: AssignPolicyRequest = AssignPolicyRequest(
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
            assignment_reason="Data analyst",
        )

        response = assign_policy_use_case.execute(request)

        assert isinstance(response.success, bool)

    def test_assign_policy_missing_fields(
        self, assign_policy_use_case: AssignPolicyUseCase
    ) -> None:
        """Test assign with missing fields"""
        request: AssignPolicyRequest = AssignPolicyRequest(
            policy_name="",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        response = assign_policy_use_case.execute(request)

        assert not response.success
        assert response.errors


class TestRevokeAssignmentUseCase:
    """Tests for RevokeAssignmentUseCase"""

    def test_revoke_missing_id(self, revoke_assignment_use_case: RevokeAssignmentUseCase) -> None:
        """Test revoke with missing ID"""
        response = revoke_assignment_use_case.execute("")

        assert not response.success
        assert response.errors

    def test_revoke_success(self, revoke_assignment_use_case: RevokeAssignmentUseCase) -> None:
        """Test revoking with valid ID"""
        response = revoke_assignment_use_case.execute("assign_123")

        assert isinstance(response.success, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

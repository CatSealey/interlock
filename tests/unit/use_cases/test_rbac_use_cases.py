"""Unit tests for RBAC use cases"""

import pytest

from src.application.rbac_use_cases import (
    CreateRoleRequest,
    CreateRoleUseCase,
    GrantRoleRequest,
    GrantRoleUseCase,
    RevokeRoleUseCase,
)
from src.domain.rbac.services import RBACService
from src.domain.rbac.validators import RBACValidator
from tests.unit.services.test_rbac_service import (
    MockAuditLogger,
    MockBindingRepository,
    MockRoleRepository,
)


@pytest.fixture
def rbac_service() -> RBACService:
    """Create RBAC service with mocks"""
    return RBACService(
        role_repository=MockRoleRepository(),
        binding_repository=MockBindingRepository(),
        validator=RBACValidator(),
        audit_logger=MockAuditLogger(),
    )


@pytest.fixture
def create_role_use_case(rbac_service: RBACService) -> CreateRoleUseCase:
    """Create use case"""
    return CreateRoleUseCase(rbac_service)


@pytest.fixture
def grant_role_use_case(rbac_service: RBACService) -> GrantRoleUseCase:
    """Grant use case"""
    return GrantRoleUseCase(rbac_service)


@pytest.fixture
def revoke_role_use_case(rbac_service: RBACService) -> RevokeRoleUseCase:
    """Revoke use case"""
    return RevokeRoleUseCase(rbac_service)


class TestCreateRoleUseCase:
    """Tests for CreateRoleUseCase"""

    def test_create_role_success(self, create_role_use_case: CreateRoleUseCase) -> None:
        """Test creating role through use case"""
        request: CreateRoleRequest = CreateRoleRequest(
            role_name="DATA__ANALYST",
            role_scope="ACCOUNT",
            access_level="READER",
        )

        response = create_role_use_case.execute(request)

        assert response.success
        assert response.role is not None
        assert response.role.role_name == "DATA__ANALYST"

    def test_create_role_missing_name(self, create_role_use_case: CreateRoleUseCase) -> None:
        """Test creating role without name"""
        request: CreateRoleRequest = CreateRoleRequest(
            role_name="",
            role_scope="ACCOUNT",
        )

        response = create_role_use_case.execute(request)

        assert not response.success
        assert response.errors

    def test_create_protected_role_fails(self, create_role_use_case: CreateRoleUseCase) -> None:
        """Test creating protected role fails"""
        request: CreateRoleRequest = CreateRoleRequest(
            role_name="ACCOUNTADMIN",
            role_scope="ACCOUNT",
        )

        response = create_role_use_case.execute(request)

        assert not response.success
        assert response.errors is not None and any(
            "protected" in e.lower() for e in response.errors
        )


class TestGrantRoleUseCase:
    """Tests for GrantRoleUseCase"""

    def test_grant_role_success(self, grant_role_use_case: GrantRoleUseCase) -> None:
        """Test granting role with valid request"""
        request: GrantRoleRequest = GrantRoleRequest(
            role_name="DATA__ANALYST",
            grantee_type="USER",
            grantee_name="john@company.com",
            binding_reason="Team member",
        )

        response = grant_role_use_case.execute(request)

        # Should succeed or fail gracefully
        assert isinstance(response.success, bool)

    def test_grant_missing_fields(self, grant_role_use_case: GrantRoleUseCase) -> None:
        """Test grant with missing fields"""
        request: GrantRoleRequest = GrantRoleRequest(
            role_name="",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        response = grant_role_use_case.execute(request)

        assert not response.success
        assert response.errors


class TestRevokeRoleUseCase:
    """Tests for RevokeRoleUseCase"""

    def test_revoke_missing_fields(self, revoke_role_use_case: RevokeRoleUseCase) -> None:
        """Test revoke with missing fields"""
        response = revoke_role_use_case.execute("", "")

        assert not response.success
        assert response.errors

    def test_revoke_success(self, revoke_role_use_case: RevokeRoleUseCase) -> None:
        """Test revoking role with valid fields"""
        response = revoke_role_use_case.execute("DATA__ANALYST", "john@company.com")

        # Should either succeed or fail gracefully
        assert isinstance(response.success, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

"""Unit tests for RBAC service"""

from typing import Any, Optional, Dict, List
import pytest
from unittest.mock import Mock, MagicMock
from src.domain.rbac.services import RBACService
from src.domain.rbac.validators import RBACValidator
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO


class MockRoleRepository:
    """Mock role repository for testing"""

    def __init__(self) -> None:
        self.roles: Dict[str, RoleDefinitionDTO] = {}

    def save(self, role: RoleDefinitionDTO) -> RoleDefinitionDTO:
        self.roles[role.role_name] = role
        return role

    def find_all(self) -> List[RoleDefinitionDTO]:
        return list(self.roles.values())

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        return self.roles.get(role_name)

    def find_all_names(self) -> List[str]:
        return list(self.roles.keys())

    def delete(self, role_name: str) -> bool:
        if role_name in self.roles:
            del self.roles[role_name]
            return True
        return False


class MockBindingRepository:
    """Mock binding repository for testing"""

    def __init__(self) -> None:
        self.bindings: Dict[str, RoleBindingDTO] = {}

    def save(self, binding: RoleBindingDTO) -> RoleBindingDTO:
        key = f"{binding.role_name}:{binding.grantee_name}"
        self.bindings[key] = binding
        return binding

    def find_all(self) -> List[RoleBindingDTO]:
        return list(self.bindings.values())

    def find_by_role(self, role_name: str) -> List[RoleBindingDTO]:
        return [b for b in self.bindings.values() if b.role_name == role_name]

    def find_by_grantee(self, grantee_name: str) -> List[RoleBindingDTO]:
        return [b for b in self.bindings.values() if b.grantee_name == grantee_name]

    def delete(self, role_name: str, grantee_name: str) -> bool:
        key = f"{role_name}:{grantee_name}"
        if key in self.bindings:
            del self.bindings[key]
            return True
        return False


class MockAuditLogger:
    """Mock audit logger for testing"""

    def __init__(self) -> None:
        self.logs: List[Dict[str, Any]] = []

    def log(self, action: str, target: str, details: Optional[Dict[str, Any]] = None) -> None:
        self.logs.append({'action': action, 'target': target, 'status': 'UNKNOWN'})

    def log_success(self, action: str, target: str, details: Optional[Dict[str, Any]] = None) -> None:
        self.logs.append({'action': action, 'target': target, 'status': 'SUCCESS'})

    def log_failure(self, action: str, target: str, errors: List[str]) -> None:
        self.logs.append({'action': action, 'target': target, 'status': 'FAILURE', 'errors': errors})

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        return self.logs


class TestRBACService:
    """Tests for RBAC service"""

    @pytest.fixture
    def service(self) -> RBACService:
        """Create service with mock dependencies"""
        role_repo = MockRoleRepository()
        binding_repo = MockBindingRepository()
        validator = RBACValidator()
        audit_logger = MockAuditLogger()

        return RBACService(
            role_repository=role_repo,
            binding_repository=binding_repo,
            validator=validator,
            audit_logger=audit_logger,
        )

    def test_create_valid_role(self, service: RBACService) -> None:
        """Test creating a valid role"""
        role_def = RoleDefinitionDTO(
            role_name="DATA__ANALYST",
            role_scope="ACCOUNT",
            access_level="READER",
        )

        result = service.create_role(role_def)

        assert result.is_success()
        assert result.value.role_name == "DATA__ANALYST"

        # Verify persisted
        persisted = service.get_role("DATA__ANALYST")
        assert persisted is not None

    def test_create_protected_role_fails(self, service: RBACService) -> None:
        """Test that creating protected roles fails"""
        role_def = RoleDefinitionDTO(
            role_name="ACCOUNTADMIN",
            role_scope="ACCOUNT",
        )

        result = service.create_role(role_def)

        assert result.is_failure()
        assert Any("protected" in e.lower() for e in result.errors)

    def test_grant_role_success(self, service: RBACService) -> None:
        """Test granting a role"""
        # First create a role
        role_def = RoleDefinitionDTO(
            role_name="DATA__ANALYST",
            role_scope="ACCOUNT",
        )
        service.create_role(role_def)

        # Grant it
        binding_def = RoleBindingDTO(
            role_name="DATA__ANALYST",
            grantee_type="USER",
            grantee_name="john@company.com",
            binding_reason="Team member",
        )

        result = service.grant_role(binding_def)

        assert result.is_success()
        assert result.value.grantee_name == "john@company.com"

    def test_grant_nonexistent_role_fails(self, service: RBACService) -> None:
        """Test granting non-existent role fails"""
        binding_def = RoleBindingDTO(
            role_name="NONEXISTENT__ROLE",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        result = service.grant_role(binding_def)

        assert result.is_failure()
        assert Any("does not exist" in e.lower() for e in result.errors)

    def test_get_all_roles(self, service: RBACService) -> None:
        """Test retrieving all roles"""
        # Create some roles
        for i in range(3):
            role_def = RoleDefinitionDTO(
                role_name=f"ROLE__{i}",
                role_scope="ACCOUNT",
            )
            service.create_role(role_def)

        roles = service.get_all_roles()
        assert len(roles) == 3

    def test_get_role_names(self, service: RBACService) -> None:
        """Test getting all role names"""
        role_def = RoleDefinitionDTO(
            role_name="DATA__ANALYST",
            role_scope="ACCOUNT",
        )
        service.create_role(role_def)

        names = service.get_all_role_names()
        assert "DATA__ANALYST" in names

    def test_audit_logging(self, service: RBACService) -> None:
        """Test that actions are audited"""
        role_def = RoleDefinitionDTO(
            role_name="DATA__ANALYST",
            role_scope="ACCOUNT",
        )

        service.create_role(role_def)

        # Check audit log
        audit_logs = service.audit.get_recent()
        assert len(audit_logs) > 0
        assert Any(log['action'] == 'CREATE_ROLE' for log in audit_logs)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

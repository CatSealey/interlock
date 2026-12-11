"""Unit tests for RBAC service"""

from typing import Optional, Dict, List, Any
import pytest
from src.domain.rbac.services import RBACService
from src.domain.rbac.validators import RBACValidator
from src.domain.rbac.contracts import RoleDefinitionDTO, RoleBindingDTO


class MockRoleRepository:
    """Mock role repository for testing"""

    def __init__(self) -> None:
        self.roles: Dict[str, RoleDefinitionDTO] = {}

    def save(self, entity: RoleDefinitionDTO) -> RoleDefinitionDTO:
        """Save a role definition"""
        self.roles[entity.role_name] = entity
        return entity

    def find_all(self) -> List[RoleDefinitionDTO]:
        """Return all role definitions"""
        return list(self.roles.values())

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        """Find a role definition by name"""
        return self.roles.get(role_name)

    def find_all_names(self) -> List[str]:
        """Return all role names"""
        return list(self.roles.keys())

    def delete(self, entity_id: str) -> bool:
        """Delete a role definition by name"""
        if entity_id in self.roles:
            del self.roles[entity_id]
            return True
        return False


class MockBindingRepository:
    """Mock binding repository for testing"""

    def __init__(self) -> None:
        self.bindings: Dict[str, RoleBindingDTO] = {}

    def save(self, entity: RoleBindingDTO) -> RoleBindingDTO:
        """Save a role binding"""
        key = f"{entity.role_name}:{entity.grantee_name}"
        self.bindings[key] = entity
        return entity

    def find_all(self) -> List[RoleBindingDTO]:
        """Return all role bindings"""
        return list(self.bindings.values())

    def find_by_role(self, role_name: str) -> List[RoleBindingDTO]:
        """Return all role bindings for a specific role"""
        return [b for b in self.bindings.values() if b.role_name == role_name]

    def find_by_grantee(self, grantee_name: str) -> List[RoleBindingDTO]:
        """Return all role bindings for a specific grantee"""
        return [b for b in self.bindings.values() if b.grantee_name == grantee_name]

    def delete(self, entity_id: str) -> bool:
        """Delete a role binding by composite key"""
        if entity_id in self.bindings:
            del self.bindings[entity_id]
            return True
        return False

    def delete_binding(self, role_name: str, grantee_name: str) -> bool:
        """Delete a role binding by role name and grantee name"""
        entity_id = f"{role_name}:{grantee_name}"
        return self.delete(entity_id)


class MockAuditLogger:
    """Mock audit logger for testing"""

    def __init__(self) -> None:
        self.logs: List[Dict[str, Any]] = []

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
        """Log an event"""
        del details, entity_type, entity_id, resource, reason, kwargs
        self.logs.append({'action': action, 'target': target, 'status': 'UNKNOWN'})

    def log_success(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        resource: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log a successful event"""
        del details, resource, kwargs
        self.logs.append({'action': action, 'target': target, 'status': 'SUCCESS'})

    def log_failure(
        self,
        action: str,
        target: Optional[str] = None,
        errors: Optional[List[str]] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log a failure event"""
        del resource, reason, kwargs
        self.logs.append(
            {'action': action, 'target': target, 'status': 'FAILURE', 'errors': errors})

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Return recent logs, up to the specified limit"""
        del limit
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
        assert result.value is not None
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
        assert any("protected" in e.lower() for e in result.errors or [])

    def test_bespoke_role_requires_justification_and_valid_review_cycle(
            self, service: RBACService) -> None:
        """Test that bespoke roles require justification and valid review cycle"""
        result = service.create_role(RoleDefinitionDTO(
            role_name="DATA__EXCEPTION",
            role_scope="ACCOUNT",
            is_bespoke=True,
            business_owner="owner@example.com",
            review_frequency_days=60,
        ))

        assert result.is_failure()
        assert any("justification" in error.lower() for error in result.errors or [])
        assert any("30, 90, or 365" in error for error in result.errors or [])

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
        assert result.value is not None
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
        assert result.errors is not None
        assert any("does not exist" in e.lower() for e in result.errors)

    def test_get_all_roles(self, service: RBACService) -> None:
        """Test retrieving all roles"""
        # Create some roles
        for i in range(3):
            role_def = RoleDefinitionDTO(
                role_name=f"ROLE__{i}",
                role_scope="ACCOUNT",
            )
            service.create_role(role_def)

        roles_result = service.get_all_roles()
        assert roles_result.is_success()
        assert roles_result.value is not None
        assert len(roles_result.value) == 3

    def test_get_role_names(self, service: RBACService) -> None:
        """Test getting all role names"""
        role_def = RoleDefinitionDTO(
            role_name="DATA__ANALYST",
            role_scope="ACCOUNT",
        )
        service.create_role(role_def)

        names_result = service.get_all_role_names()
        assert names_result.is_success()
        assert names_result.value is not None
        assert "DATA__ANALYST" in names_result.value

    def test_archive_role_disables_without_deleting(
            self, service: RBACService) -> None:
        """Test that archiving a role disables it without deleting"""
        service.create_role(RoleDefinitionDTO(role_name="DATA__ANALYST", role_scope="ACCOUNT"))

        result = service.archive_role("DATA__ANALYST")

        assert result.is_success()
        assert result.value is not None
        assert not result.value.is_enabled
        assert service.get_role("DATA__ANALYST").value is not None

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
        assert any(log['action'] == 'CREATE_ROLE' for log in audit_logs)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

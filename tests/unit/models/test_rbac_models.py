"""Unit tests for RBAC domain models"""

from typing import Any, List
import pytest
from src.domain.rbac.models import RoleDefinition, RoleScope, RoleBinding


class TestRoleDefinition:
    """Tests for RoleDefinition model"""

    def test_create_valid_account_role(self) -> None:
        """Test creating a valid account-scoped role"""
        role: RoleDefinition = RoleDefinition(
            role_name="DATA__ANALYST",
            role_scope=RoleScope.ACCOUNT,
            access_level="READER",
            is_bespoke=False,
        )

        assert role.role_name == "DATA__ANALYST"
        assert role.role_scope == RoleScope.ACCOUNT
        assert role.is_account_scope()
        assert not role.is_database_scope()
        assert not role.is_protected()
        assert role.can_be_modified()

    def test_validate_naming_convention(self) -> None:
        """Test role naming validation"""
        role: RoleDefinition = RoleDefinition(
            role_name="INVALID_ROLE",  # Missing __
            role_scope=RoleScope.ACCOUNT,
        )

        errors: List[str] = role.validate()
        assert len(errors) > 0
        assert Any("naming convention" in e.lower() for e in errors)

    def test_protected_role_cannot_be_created(self) -> None:
        """Test that protected roles cannot be created"""
        role: RoleDefinition = RoleDefinition(
            role_name="ACCOUNTADMIN",
            role_scope=RoleScope.ACCOUNT,
        )

        assert role.is_protected()
        errors: List[str] = role.validate()
        assert Any("protected" in e.lower() for e in errors)

    def test_database_scope_requires_database_name(self) -> None:
        """Test that database scope requires database name"""
        role: RoleDefinition = RoleDefinition(
            role_name="TEST__ANALYST",
            role_scope=RoleScope.DATABASE,
            # Missing database_name
        )

        errors: List[str] = role.validate()
        assert len(errors) > 0
        assert Any("database name" in e.lower() for e in errors)

    def test_bespoke_role_requires_business_owner(self) -> None:
        """Test that bespoke roles require a business owner"""
        role: RoleDefinition = RoleDefinition(
            role_name="TEST__CUSTOM",
            role_scope=RoleScope.ACCOUNT,
            is_bespoke=True,
            # Missing business_owner
        )

        errors: List[str] = role.validate()
        assert len(errors) > 0
        assert Any("business owner" in e.lower() for e in errors)

    def test_role_serialization(self) -> None:
        """Test role to/from dict conversion"""
        role: RoleDefinition = RoleDefinition(
            role_name="DATA__ENGINEER",
            role_scope=RoleScope.ACCOUNT,
            access_level="WRITER",
            business_owner="john@company.com",
        )

        # Convert to dict
        data = role.to_dict()
        assert data['ROLE_NAME'] == "DATA__ENGINEER"
        assert data['ROLE_SCOPE'] == "ACCOUNT"

        # Convert back
        restored: RoleDefinition = RoleDefinition.from_dict(data)
        assert restored == role


class TestRoleBinding:
    """Tests for RoleBinding model"""

    def test_create_user_binding(self) -> None:
        """Test creating a user binding"""
        binding: RoleBinding = RoleBinding(
            role_name="DATA__ANALYST",
            grantee_type="USER",
            grantee_name="john@company.com",
            binding_reason="Team member",
        )

        assert binding.is_user_binding()
        assert not binding.is_role_binding()

    def test_create_role_binding(self) -> None:
        """Test creating a role binding"""
        binding: RoleBinding = RoleBinding(
            role_name="DATA__ANALYST",
            grantee_type="ROLE",
            grantee_name="ANALYTICS_TEAM",
        )

        assert not binding.is_user_binding()
        assert binding.is_role_binding()

    def test_binding_not_expired(self) -> None:
        """Test non-expired binding"""
        binding: RoleBinding = RoleBinding(
            role_name="TEST_ROLE",
            grantee_type="USER",
            grantee_name="user@example.com",
            expires_at="2099-12-31T23:59:59",
        )

        assert not binding.is_expired()

    def test_binding_serialization(self) -> None:
        """Test binding to/from dict conversion"""
        binding: RoleBinding = RoleBinding(
            role_name="DATA__ENGINEER",
            grantee_type="USER",
            grantee_name="alice@company.com",
            binding_reason="Hired",
        )

        data = binding.to_dict()
        restored: RoleBinding = RoleBinding.from_dict(data)
        assert restored == binding


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

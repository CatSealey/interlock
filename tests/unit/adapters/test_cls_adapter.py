"""Unit tests for CLS adapter - API endpoint integration."""

from typing import Any, Dict, Optional
import pytest


@pytest.fixture
def cls_adapter(cls_validator: Any, audit_logger: Any) -> Any:
    """Create CLS adapter with mocked dependencies."""
    from src.domain.column_level_security.adapter import CLSServiceAdapter
    from src.domain.column_level_security.services import CLSService

    # Mock database session
    mock_db: Optional[Any] = None
    service = CLSService(audit_logger=audit_logger, validator=cls_validator)
    return CLSServiceAdapter(mock_db, workspace_id=1, connector_id=1, service=service)


class TestCLSAdapterBasic:
    """Tests for basic CLS adapter functionality."""

    def test_adapter_creation(self, cls_adapter: Any) -> None:
        """Test adapter is properly initialized."""
        assert cls_adapter is not None
        assert cls_adapter.workspace_id == 1
        assert cls_adapter.connector_id == 1

    def test_create_policy(self, cls_adapter: Any) -> None:
        """Test creating policy via adapter."""
        result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="user_security",
            description="User data protection",
            created_by="admin",
        )

        assert result["success"] is True
        assert result["policy"]["policy_name"] == "user_security"

    def test_list_policies(self, cls_adapter: Any) -> None:
        """Test listing all policies."""
        cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy1",
            created_by="admin",
        )

        result: Dict[str, Any] = cls_adapter.list_column_security_policies()

        assert result["success"] is True
        assert result["count"] >= 1

    def test_get_policy(self, cls_adapter: Any) -> None:
        """Test retrieving a specific policy."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="test_policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        result: Dict[str, Any] = cls_adapter.get_policy(policy_id)

        assert result["success"] is True
        assert result["policy"]["policy_id"] == policy_id

    def test_delete_policy(self, cls_adapter: Any) -> None:
        """Test deleting a policy."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="delete_test",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        result: Dict[str, Any] = cls_adapter.delete_policy(policy_id)

        assert result["success"] is True


class TestCLSAdapterMaskingRules:
    """Tests for masking rule operations."""

    def test_create_masking_rule(self, cls_adapter: Any) -> None:
        """Test creating masking rule via adapter."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        rule_result: Dict[str, Any] = cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="email",
            strategy="PARTIAL",
            parameters={"show_first": 2, "show_last": 3},
        )

        assert rule_result["success"] is True
        assert rule_result["rule"]["column_id"] == "email"
        assert rule_result["rule"]["strategy"] == "PARTIAL"

    def test_list_masking_rules(self, cls_adapter: Any) -> None:
        """Test listing masking rules."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="email",
            strategy="PARTIAL",
            parameters={"show_first": 2, "show_last": 3},
        )

        result: Dict[str, Any] = cls_adapter.list_masking_rules()

        assert result["success"] is True
        assert result["count"] >= 1

    def test_update_masking_rule(self, cls_adapter: Any) -> None:
        """Test updating masking rule via adapter."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        rule_result: Dict[str, Any] = cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="ssn",
            strategy="PARTIAL",
            parameters={"show_first": 3, "show_last": 4},
        )
        rule_id: Any = rule_result["rule"]["rule_id"]

        # Update the rule - note: rule_id only, no policy_id
        update_result: Dict[str, Any] = cls_adapter.update_masking_rule(
            rule_id=rule_id,
            strategy="HASH",
            parameters={"algorithm": "SHA256"},
        )

        assert update_result["success"] is True

    def test_update_masking_rule_strategy_only(self, cls_adapter: Any) -> None:
        """Test updating only masking rule strategy."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        rule_result: Dict[str, Any] = cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="ssn",
            strategy="PARTIAL",
            parameters={"show_first": 3, "show_last": 4},
        )
        rule_id: Any = rule_result["rule"]["rule_id"]

        # Update strategy only
        update_result: Dict[str, Any] = cls_adapter.update_masking_rule(
            rule_id=rule_id,
            strategy="REDACT",
        )

        assert update_result["success"] is True

    def test_delete_masking_rule(self, cls_adapter: Any) -> None:
        """Test deleting masking rule via adapter."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        rule_result: Dict[str, Any] = cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="email",
            strategy="PARTIAL",
            parameters={"show_first": 2, "show_last": 3},
        )
        rule_id: Any = rule_result["rule"]["rule_id"]

        # Delete the rule - note: rule_id only, no policy_id
        delete_result: Dict[str, Any] = cls_adapter.delete_masking_rule(rule_id)

        assert delete_result["success"] is True

    def test_delete_nonexistent_masking_rule_fails(self, cls_adapter: Any) -> None:
        """Test deleting non-existent masking rule fails."""
        result: Dict[str, Any] = cls_adapter.delete_masking_rule("nonexistent")

        assert result["success"] is False
        assert "error" in result


class TestCLSAdapterPermissions:
    """Tests for permission operations."""

    def test_grant_column_permission(self, cls_adapter: Any, audit_logger: Any) -> None:
        """Test granting column permission via adapter."""
        perm_result: Dict[str, Any] = cls_adapter.grant_column_permission(
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
            reason="Analyst needs access",
        )

        assert perm_result["success"] is True
        assert perm_result["permission"]["grantee_name"] == "analyst"
        assert audit_logger.was_called("log_success")

    def test_grant_permission_different_types(self, cls_adapter: Any) -> None:
        """Test granting permissions to different grantee types."""
        result1: Dict[str, Any] = cls_adapter.grant_column_permission(
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )
        result2: Dict[str, Any] = cls_adapter.grant_column_permission(
            column_id="email",
            grantee_type="USER",
            grantee_name="john.doe",
            permission_type="ALLOW",
        )

        assert result1["success"] is True
        assert result2["success"] is True

    def test_revoke_column_permission(self, cls_adapter: Any, audit_logger: Any) -> None:
        """Test revoking column permission."""
        perm_result: Dict[str, Any] = cls_adapter.grant_column_permission(
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )
        perm_id: Any = perm_result["permission"]["permission_id"]

        revoke_result: Dict[str, Any] = cls_adapter.revoke_column_permission(perm_id)

        assert revoke_result["success"] is True
        assert audit_logger.was_called("log_success")

    def test_revoke_nonexistent_permission_fails(self, cls_adapter: Any) -> None:
        """Test revoking non-existent permission fails."""
        result: Dict[str, Any] = cls_adapter.revoke_column_permission("nonexistent")

        assert result["success"] is False
        assert "error" in result

    def test_list_permissions(self, cls_adapter: Any) -> None:
        """Test listing column permissions."""
        cls_adapter.grant_column_permission(
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )

        result: Dict[str, Any] = cls_adapter.list_permissions()

        assert result["success"] is True
        assert result["permissions"] is not None

    def test_list_permissions_by_column(self, cls_adapter: Any) -> None:
        """Test listing permissions for a specific column."""
        cls_adapter.grant_column_permission(
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )
        cls_adapter.grant_column_permission(
            column_id="email",
            grantee_type="ROLE",
            grantee_name="manager",
            permission_type="ALLOW",
        )

        result: Dict[str, Any] = cls_adapter.list_permissions(column_id="ssn")

        assert result["success"] is True
        # Should only have SSN permissions
        assert all(p["column_id"] == "ssn" for p in result["permissions"])


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

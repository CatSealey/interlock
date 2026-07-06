"""Unit tests for CLS adapter - API endpoint integration."""

import pytest
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional


@pytest.fixture
def cls_adapter(cls_validator: Any, audit_logger: Any) -> Any:
    """Create CLS adapter with mocked dependencies."""
    from src.domain_services.column_level_security_adapter import CLSServiceAdapter

    # Mock database session
    mock_db: Optional[Any] = None
    adapter: Any = CLSServiceAdapter(mock_db, workspace_id=1, connector_id=1)
    adapter.service.validator = cls_validator
    adapter.service.audit_logger = audit_logger
    return adapter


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


class TestCLSAdapterMaskingRuleUpdates:
    """Tests for masking rule update/delete endpoints - NEW FUNCTIONALITY."""

    def test_update_masking_rule(self, cls_adapter: Any, audit_logger: Any) -> None:
        """Test updating masking rule via adapter."""
        # Create policy and rule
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
        rule_id: Any = rule_result["rule"]["rule_id"]

        # Update the rule
        update_result: Dict[str, Any] = cls_adapter.update_masking_rule(
            policy_id=policy_id,
            rule_id=rule_id,
            strategy="HASH",
            parameters={"algorithm": "SHA256"},
        )

        assert update_result["success"] is True
        assert update_result["rule"]["strategy"] == "HASH"
        assert update_result["rule"]["parameters"]["algorithm"] == "SHA256"
        assert audit_logger.was_called("log_success")

    def test_update_masking_rule_strategy_only(self, cls_adapter: Any) -> None:
        """Test updating only masking rule strategy."""
        # Create policy and rule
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

        # Update strategy only, keep parameters
        update_result: Dict[str, Any] = cls_adapter.update_masking_rule(
            policy_id=policy_id,
            rule_id=rule_id,
            strategy="REDACT",
        )

        assert update_result["success"] is True
        assert update_result["rule"]["strategy"] == "REDACT"

    def test_delete_masking_rule(self, cls_adapter: Any, audit_logger: Any) -> None:
        """Test deleting masking rule via adapter."""
        # Create policy and rule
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

        # Delete the rule
        delete_result: Dict[str, Any] = cls_adapter.delete_masking_rule(
            policy_id=policy_id,
            rule_id=rule_id,
        )

        assert delete_result["success"] is True
        assert audit_logger.was_called("log_success")

    def test_delete_nonexistent_masking_rule_fails(self, cls_adapter: Any) -> None:
        """Test deleting non-existent masking rule fails."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        result: Dict[str, Any] = cls_adapter.delete_masking_rule(
            policy_id=policy_id,
            rule_id="nonexistent",
        )

        assert result["success"] is False
        assert "error" in result

    def test_get_masking_rule(self, cls_adapter: Any) -> None:
        """Test retrieving specific masking rule."""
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

        get_result: Dict[str, Any] = cls_adapter.get_masking_rule(policy_id, rule_id)

        assert get_result["success"] is True
        assert get_result["rule"]["rule_id"] == rule_id


class TestCLSAdapterPermissionUpdates:
    """Tests for permission update endpoint - NEW FUNCTIONALITY."""

    def test_update_permission_type(self, cls_adapter: Any, audit_logger: Any) -> None:
        """Test updating permission type."""
        # Create policy and column
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        # Grant ALLOW permission
        perm_result: Dict[str, Any] = cls_adapter.grant_column_access(
            policy_id=policy_id,
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )
        perm_id: Any = perm_result["permission"]["permission_id"]

        # Create masking rule
        rule_result: Dict[str, Any] = cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="ssn",
            strategy="PARTIAL",
            parameters={"show_first": 3, "show_last": 4},
        )
        rule_id: Any = rule_result["rule"]["rule_id"]

        # Update permission to MASKED
        update_result: Dict[str, Any] = cls_adapter.update_column_permission(
            policy_id=policy_id,
            permission_id=perm_id,
            permission_type="MASKED",
            masking_rule_id=rule_id,
        )

        assert update_result["success"] is True
        assert update_result["permission"]["permission_type"] == "MASKED"
        assert update_result["permission"]["masking_rule_id"] == rule_id
        assert audit_logger.was_called("log_success")

    def test_update_permission_expiration(self, cls_adapter: Any) -> None:
        """Test updating permission expiration date."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        perm_result: Dict[str, Any] = cls_adapter.grant_column_access(
            policy_id=policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="contractor",
            permission_type="ALLOW",
        )
        perm_id: Any = perm_result["permission"]["permission_id"]

        # Update with expiration
        expires_at: str = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
        update_result: Dict[str, Any] = cls_adapter.update_column_permission(
            policy_id=policy_id,
            permission_id=perm_id,
            expires_at=expires_at,
        )

        assert update_result["success"] is True
        assert update_result["permission"]["expires_at"] is not None

    def test_update_permission_remove_expiration(self, cls_adapter: Any) -> None:
        """Test removing permission expiration (making it indefinite)."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        expires_at: datetime = datetime.now(timezone.utc) + timedelta(days=30)
        perm_result: Dict[str, Any] = cls_adapter.grant_column_access(
            policy_id=policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )
        perm_id: Any = perm_result["permission"]["permission_id"]

        # Add expiration
        cls_adapter.update_column_permission(
            policy_id=policy_id,
            permission_id=perm_id,
            expires_at=expires_at.isoformat(),
        )

        # Remove expiration
        update_result: Dict[str, Any] = cls_adapter.update_column_permission(
            policy_id=policy_id,
            permission_id=perm_id,
            expires_at=None,
        )

        assert update_result["success"] is True
        assert update_result["permission"]["expires_at"] is None

    def test_get_permission(self, cls_adapter: Any) -> None:
        """Test retrieving specific permission."""
        policy_result: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="policy",
            created_by="admin",
        )
        policy_id: Any = policy_result["policy"]["policy_id"]

        perm_result: Dict[str, Any] = cls_adapter.grant_column_access(
            policy_id=policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="ALLOW",
        )
        perm_id: Any = perm_result["permission"]["permission_id"]

        get_result: Dict[str, Any] = cls_adapter.get_column_permission(policy_id, perm_id)

        assert get_result["success"] is True
        assert get_result["permission"]["permission_id"] == perm_id


class TestCLSAdapterComplexScenarios:
    """Tests for complex CLS adapter scenarios."""

    def test_complete_cls_policy_workflow(self, cls_adapter: Any) -> None:
        """Test complete workflow: create policy, add columns, rules, permissions."""
        # Create policy
        policy: Dict[str, Any] = cls_adapter.create_column_security_policy(
            table_name="USERS",
            policy_name="complete_test",
            description="Complete workflow test",
            created_by="admin",
        )
        policy_id: Any = policy["policy"]["policy_id"]

        # Add column
        cls_adapter.add_column_to_policy(
            policy_id=policy_id,
            column_name="ssn",
            data_type="VARCHAR",
            sensitivity_level="RESTRICTED",
            contains_pii=True,
        )

        # Create masking rule
        rule: Dict[str, Any] = cls_adapter.create_masking_rule(
            policy_id=policy_id,
            column_id="ssn",
            strategy="PARTIAL",
            parameters={"show_first": 3, "show_last": 4},
        )
        rule_id: Any = rule["rule"]["rule_id"]

        # Grant permission with masking
        perm: Dict[str, Any] = cls_adapter.grant_column_access(
            policy_id=policy_id,
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type="MASKED",
            masking_rule_id=rule_id,
            reason="Analyst needs masked SSN",
        )
        perm_id: Any = perm["permission"]["permission_id"]

        # Verify everything is in place
        coverage: Dict[str, Any] = cls_adapter.analyze_column_coverage(policy_id)
        assert coverage["success"] is True
        assert coverage["analysis"]["total_columns"] == 1
        assert coverage["analysis"]["masked_columns"] == 1

        # Update masking rule
        updated_rule: Dict[str, Any] = cls_adapter.update_masking_rule(
            policy_id=policy_id,
            rule_id=rule_id,
            strategy="HASH",
            parameters={"algorithm": "SHA256"},
        )
        assert updated_rule["success"] is True

        # Update permission to use new rule (but keep same strategy for this test)
        updated_perm: Dict[str, Any] = cls_adapter.update_column_permission(
            policy_id=policy_id,
            permission_id=perm_id,
            permission_type="MASKED",
            masking_rule_id=rule_id,
        )
        assert updated_perm["success"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

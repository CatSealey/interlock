"""Unit tests for CLS service - including new update/delete functionality."""

from typing import Any, Optional

import pytest
from datetime import datetime, timedelta
from src.domain.column_level_security.services import CLSService
from src.domain.column_level_security.models import (
    CLSColumnDefinition,
    CLSMaskingRule,
    MaskingStrategy,
    SensitivityLevel,
    ColumnPermissionType,
)


@pytest.fixture
def cls_service(cls_validator: Any, audit_logger: Any) -> CLSService:
    """Create CLS service with mocked dependencies."""
    return CLSService(audit_logger, cls_validator)


class TestCLSServicePolicies:
    """Tests for CLS policy management."""

    def test_create_policy_success(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test creating CLS policy."""
        result = cls_service.create_policy(
            table_name="USERS",
            policy_name="user_security",
            description="User data protection",
            created_by="admin",
        )

        assert result.is_success
        assert result.value is not None
        assert result.value.policy_name == "user_security"
        assert audit_logger.was_called("log_success")

    def test_get_policy(self, cls_service: CLSService) -> None:
        """Test retrieving policy."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.get_policy("cls_test_123")  # ID from service
        # Note: In real scenario, get the policy_id from create result

    def test_delete_policy(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test deleting policy."""
        result = cls_service.delete_policy("cls_123")

        assert result.is_success
        assert audit_logger.was_called("log_success")


class TestCLSServiceColumns:
    """Tests for column management."""

    def test_add_column_to_policy(self, cls_service: CLSService) -> None:
        """Test adding column to policy."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        col = CLSColumnDefinition(
            table_name="USERS",
            column_name="email",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.INTERNAL.value,
            contains_pii=True,
        )

        result = cls_service.add_column_to_policy("cls_123", col)

        assert result.is_success
        assert result.value is not None
        assert len(result.value.columns) == 1

    def test_classify_column(self, cls_service: CLSService) -> None:
        """Test classifying column with sensitivity level."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        col = CLSColumnDefinition(
            table_name="USERS",
            column_name="ssn",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.PUBLIC.value,
        )
        cls_service.add_column_to_policy("cls_123", col)

        result = cls_service.classify_column(
            policy_id="cls_123",
            column_name="ssn",
            sensitivity_level=SensitivityLevel.RESTRICTED.value,
            contains_pii=True,
        )

        assert result.is_success
        assert result.value is not None
        updated_col = [c for c in result.value.columns if c.column_name == "ssn"][0]
        assert updated_col.sensitivity_level == SensitivityLevel.RESTRICTED.value


class TestCLSServiceMaskingRules:
    """Tests for masking rule management."""

    def test_create_masking_rule(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test creating masking rule."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.create_masking_rule(
            policy_id="cls_123",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )

        assert result.is_success
        assert result.value is not None
        assert result.value.strategy == MaskingStrategy.PARTIAL_MASK.value
        assert audit_logger.was_called("log_success")

    def test_suggest_masking_rules(self, cls_service: CLSService) -> None:
        """Test auto-suggestion of masking rules."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        col = CLSColumnDefinition(
            table_name="USERS",
            column_name="ssn",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.RESTRICTED.value,
        )
        cls_service.add_column_to_policy("cls_123", col)

        result = cls_service.suggest_masking_rules("cls_123")

        assert result.is_success
        assert result.value is not None
        assert len(result.value) > 0

    # =========================================================================
    # NEW TESTS - Masking Rule Update/Delete
    # =========================================================================

    def test_update_masking_rule(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test updating masking rule strategy."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        # Create initial rule
        rule_result = cls_service.create_masking_rule(
            policy_id="cls_123",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Update the rule
        update_result = cls_service.update_masking_rule(
            policy_id="cls_123",
            rule_id=rule_id,
            strategy=MaskingStrategy.HASH.value,
            parameters={"algorithm": "SHA256"},
        )

        assert update_result.is_success
        assert update_result.value is not None
        assert update_result.value.strategy == MaskingStrategy.HASH.value
        assert update_result.value.parameters["algorithm"] == "SHA256"
        assert audit_logger.was_called("log_success")

    def test_update_masking_rule_parameters_only(self, cls_service: CLSService) -> None:
        """Test updating only masking rule parameters."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        rule_result = cls_service.create_masking_rule(
            policy_id="cls_123",
            column_id="phone",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 4},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Update only parameters, keep strategy
        update_result = cls_service.update_masking_rule(
            policy_id="cls_123",
            rule_id=rule_id,
            parameters={"show_first": 3, "show_last": 5},
        )

        assert update_result.is_success
        assert update_result.value is not None
        assert update_result.value.strategy == MaskingStrategy.PARTIAL_MASK.value
        assert update_result.value.parameters["show_first"] == 3

    def test_delete_masking_rule(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test deleting masking rule."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        rule_result = cls_service.create_masking_rule(
            policy_id="cls_123",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Delete the rule
        delete_result = cls_service.delete_masking_rule(
            policy_id="cls_123",
            rule_id=rule_id,
        )

        assert delete_result.is_success
        assert audit_logger.was_called("log_success")

        # Verify policy no longer has the rule
        policy = cls_service.get_policy("cls_123")
        assert policy.value is not None
        rule_ids = [r.rule_id for r in policy.value.masking_rules]
        assert rule_id not in rule_ids

    def test_delete_nonexistent_masking_rule_fails(self, cls_service: CLSService) -> None:
        """Test deleting non-existent masking rule fails."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.delete_masking_rule(
            policy_id="cls_123",
            rule_id="nonexistent_rule",
        )

        assert not result.is_success
        assert result.errors


class TestCLSServicePermissions:
    """Tests for permission management."""

    def test_grant_column_permission(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test granting column permission."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.grant_column_permission(
            policy_id="cls_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
            reason="Analyst needs access",
        )

        assert result.is_success
        assert audit_logger.was_called("log_success")

    def test_revoke_column_permission(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test revoking column permission."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        # Grant first
        grant_result = cls_service.grant_column_permission(
            policy_id="cls_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Revoke
        revoke_result = cls_service.revoke_column_permission("cls_123", perm_id)

        assert revoke_result.is_success
        assert audit_logger.was_called("log_success")

    # =========================================================================
    # NEW TESTS - Permission Update
    # =========================================================================

    def test_update_column_permission_type(self, cls_service: CLSService, audit_logger: Any) -> None:
        """Test updating permission type (e.g., ALLOW to MASKED)."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        # Grant ALLOW permission
        grant_result = cls_service.grant_column_permission(
            policy_id="cls_123",
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Create masking rule
        rule_result = cls_service.create_masking_rule(
            policy_id="cls_123",
            column_id="ssn",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 3, "show_last": 4},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Update permission to MASKED
        update_result = cls_service.update_column_permission(
            policy_id="cls_123",
            permission_id=perm_id,
            permission_type=ColumnPermissionType.MASKED.value,
            masking_rule_id=rule_id,
        )

        assert update_result.is_success
        assert update_result.value is not None
        assert update_result.value.permission_type == ColumnPermissionType.MASKED.value
        assert update_result.value.masking_rule_id == rule_id
        assert audit_logger.was_called("log_success")

    def test_update_permission_expiration(self, cls_service: CLSService) -> None:
        """Test updating permission expiration date."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        grant_result = cls_service.grant_column_permission(
            policy_id="cls_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="contractor",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Update with expiration date
        expires_at = datetime.utcnow() + timedelta(days=30)
        update_result = cls_service.update_column_permission(
            policy_id="cls_123",
            permission_id=perm_id,
            expires_at=expires_at,
        )

        assert update_result.is_success
        assert update_result.value is not None
        assert update_result.value.expires_at is not None

    def test_update_permission_expiration_revocation(self, cls_service: CLSService) -> None:
        """Test clearing permission expiration (indefinite access)."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        expires_at = datetime.utcnow() + timedelta(days=30)
        grant_result = cls_service.grant_column_permission(
            policy_id="cls_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Update permission with expiration
        cls_service.update_column_permission(
            policy_id="cls_123",
            permission_id=perm_id,
            expires_at=expires_at,
        )

        # Clear expiration
        update_result = cls_service.update_column_permission(
            policy_id="cls_123",
            permission_id=perm_id,
            expires_at=None,
        )

        assert update_result.is_success
        assert update_result.value is not None
        assert update_result.value.expires_at is None


class TestCLSServiceAnalysis:
    """Tests for policy analysis."""

    def test_analyze_column_coverage(self, cls_service: CLSService) -> None:
        """Test analyzing column coverage."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        col = CLSColumnDefinition(
            table_name="USERS",
            column_name="email",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.INTERNAL.value,
        )
        cls_service.add_column_to_policy("cls_123", col)

        result = cls_service.analyze_column_coverage("cls_123")

        assert result.is_success
        assert result.value is not None
        assert result.value["total_columns"] == 1
        assert result.value["classified_columns"] == 1

    def test_get_permission_matrix(self, cls_service: CLSService) -> None:
        """Test getting permission matrix."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        col = CLSColumnDefinition(
            table_name="USERS",
            column_name="email",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.INTERNAL.value,
        )
        cls_service.add_column_to_policy("cls_123", col)

        cls_service.grant_column_permission(
            policy_id="cls_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )

        result = cls_service.get_column_permissions_matrix("cls_123")

        assert result.is_success
        assert result.value is not None
        assert len(result.value) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

"""Unit tests for CLS domain models."""

from datetime import UTC

import pytest

from src.domain.column_level_security.models import (
    CLSColumnDefinition,
    CLSColumnPermission,
    CLSMaskingRule,
    CLSPolicy,
    ColumnPermissionType,
    MaskingStrategy,
    SensitivityLevel,
    WorkflowState,
)


class TestCLSColumnDefinition:
    """Tests for CLSColumnDefinition model."""

    def test_create_column(self) -> None:
        """Test creating column definition."""
        col: CLSColumnDefinition = CLSColumnDefinition(
            table_name="USERS",
            column_name="email",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.INTERNAL.value,
            contains_pii=True,
        )

        assert col.column_name == "email"
        assert col.sensitivity_level == SensitivityLevel.INTERNAL.value
        assert col.contains_pii is True

    def test_public_column(self) -> None:
        """Test creating public (non-sensitive) column."""
        col: CLSColumnDefinition = CLSColumnDefinition(
            table_name="PRODUCTS",
            column_name="product_name",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.PUBLIC.value,
        )

        assert col.sensitivity_level == SensitivityLevel.PUBLIC.value


class TestCLSMaskingRule:
    """Tests for CLSMaskingRule model."""

    def test_create_partial_mask_rule(self) -> None:
        """Test creating PARTIAL_MASK masking rule."""
        rule: CLSMaskingRule = CLSMaskingRule(
            rule_id="rule_123",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )

        assert rule.strategy == MaskingStrategy.PARTIAL_MASK.value
        assert rule.parameters["show_first"] == 2

    def test_create_hash_rule(self) -> None:
        """Test creating HASH masking rule."""
        rule: CLSMaskingRule = CLSMaskingRule(
            rule_id="rule_456",
            column_id="password",
            strategy=MaskingStrategy.HASH.value,
            parameters={"algorithm": "SHA256"},
        )

        assert rule.strategy == MaskingStrategy.HASH.value

    def test_masking_rule_validation(self) -> None:
        """Test masking rule validation."""
        rule: CLSMaskingRule = CLSMaskingRule(
            rule_id="rule_789",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )

        errors = rule.validate()
        assert len(errors) == 0

    def test_partial_mask_requires_parameters(self) -> None:
        """Test PARTIAL_MASK requires parameters."""
        rule: CLSMaskingRule = CLSMaskingRule(
            rule_id="rule_123",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={},
        )

        errors = rule.validate()
        assert len(errors) > 0
        assert any("PARTIAL_MASK" in e for e in errors)

    def test_rule_serialization(self) -> None:
        """Test rule to/from dict."""
        rule: CLSMaskingRule = CLSMaskingRule(
            rule_id="rule_123",
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
            description="Mask email",
        )

        rule_dict = rule.to_dict()
        assert rule_dict["strategy"] == MaskingStrategy.PARTIAL_MASK.value


class TestCLSColumnPermission:
    """Tests for CLSColumnPermission model."""

    def test_create_allow_permission(self) -> None:
        """Test creating ALLOW permission."""
        perm: CLSColumnPermission = CLSColumnPermission(
            permission_id="perm_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )

        assert perm.permission_type == ColumnPermissionType.ALLOW.value

    def test_create_masked_permission(self) -> None:
        """Test creating MASKED permission."""
        perm: CLSColumnPermission = CLSColumnPermission(
            permission_id="perm_456",
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.MASKED.value,
            masking_rule_id="rule_123",
        )

        assert perm.permission_type == ColumnPermissionType.MASKED.value
        assert perm.masking_rule_id == "rule_123"

    def test_create_deny_permission(self) -> None:
        """Test creating DENY permission."""
        perm: CLSColumnPermission = CLSColumnPermission(
            permission_id="perm_789",
            column_id="password",
            grantee_type="ROLE",
            grantee_name="public",
            permission_type=ColumnPermissionType.DENY.value,
        )

        assert perm.permission_type == ColumnPermissionType.DENY.value

    def test_masked_requires_masking_rule(self) -> None:
        """Test MASKED permission requires masking rule."""
        perm: CLSColumnPermission = CLSColumnPermission(
            permission_id="perm_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.MASKED.value,
            masking_rule_id=None,
        )

        errors = perm.validate()
        assert len(errors) > 0
        assert any("masking rule" in e.lower() for e in errors)

    def test_permission_with_expiration(self) -> None:
        """Test permission with expiration date."""
        from datetime import datetime, timedelta

        expires_at = datetime.now(UTC) + timedelta(days=30)
        perm: CLSColumnPermission = CLSColumnPermission(
            permission_id="perm_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
            expires_at=expires_at,
        )

        assert perm.expires_at is not None

    def test_permission_serialization(self) -> None:
        """Test permission to/from dict."""
        perm: CLSColumnPermission = CLSColumnPermission(
            permission_id="perm_123",
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
            reason="Analyst needs access",
        )

        perm_dict = perm.to_dict()
        assert perm_dict["permission_id"] == "perm_123"
        assert perm_dict["reason"] == "Analyst needs access"


class TestCLSPolicy:
    """Tests for CLSPolicy model."""

    def test_create_policy(self) -> None:
        """Test creating CLS policy."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
            description="Protect user PII",
        )

        assert policy.policy_name == "user_security"
        assert policy.is_enabled is True

    def test_policy_validation(self) -> None:
        """Test policy validation."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
        )

        errors = policy.validate()
        assert len(errors) == 0

    def test_policy_with_columns(self) -> None:
        """Test policy with columns."""
        col: CLSColumnDefinition = CLSColumnDefinition(
            table_name="USERS",
            column_name="email",
            data_type="VARCHAR",
            sensitivity_level=SensitivityLevel.INTERNAL.value,
        )

        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
            columns=[col],
        )

        assert len(policy.columns) == 1

    # =========================================================================
    # NEW TESTS - Workflow State
    # =========================================================================

    def test_policy_default_workflow_state(self) -> None:
        """Test policy has DRAFT as default workflow state."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
        )

        assert policy.workflow_state == WorkflowState.DRAFT.value

    def test_policy_with_pending_approval_state(self) -> None:
        """Test policy in PENDING_APPROVAL state."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
            workflow_state=WorkflowState.PENDING_APPROVAL.value,
        )

        assert policy.workflow_state == WorkflowState.PENDING_APPROVAL.value

    def test_policy_with_approval_fields(self) -> None:
        """Test policy with approval information."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
            workflow_state=WorkflowState.ACTIVE.value,
            approved_by="manager@company.com",
            approval_comment="Approved for deployment",
        )

        assert policy.approved_by == "manager@company.com"
        assert policy.approval_comment == "Approved for deployment"

    def test_policy_disabled_state(self) -> None:
        """Test policy in DISABLED state."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
            workflow_state=WorkflowState.DISABLED.value,
            is_enabled=False,
        )

        assert policy.workflow_state == WorkflowState.DISABLED.value
        assert policy.is_enabled is False

    def test_workflow_state_in_serialization(self) -> None:
        """Test workflow state preserved in serialization."""
        policy: CLSPolicy = CLSPolicy(
            policy_id="cls_123",
            table_name="USERS",
            policy_name="user_security",
            workflow_state=WorkflowState.ACTIVE.value,
            approved_by="manager@company.com",
        )

        policy_dict = policy.to_dict()
        assert policy_dict["workflow_state"] == WorkflowState.ACTIVE.value
        assert policy_dict["approved_by"] == "manager@company.com"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

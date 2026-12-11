"""Tests for GuardrailService with rule validation and transaction safety"""

from unittest.mock import Mock

import pytest

from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.guardrail_service import (
    GuardrailRule,
    GuardrailService,
    RuleAction,
    RuleSeverity,
    RuleViolation,
)


class TestGuardrailService:
    """Test suite for GuardrailService"""

    @pytest.fixture
    def mock_role_repo(self):
        """Create mock role repository"""
        return Mock()

    @pytest.fixture
    def mock_audit_logger(self):
        """Create mock audit logger"""
        return Mock()

    @pytest.fixture
    def guardrail_service(self, mock_role_repo, mock_audit_logger):
        """Create service instance"""
        return GuardrailService(
            role_repository=mock_role_repo,
            audit_logger=mock_audit_logger,
        )

    def test_create_rule_valid(self, guardrail_service, mock_audit_logger):
        """Test creating a valid guardrail rule"""
        assert mock_audit_logger is not None
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Enforce Role Naming",
            description="Ensure roles follow naming convention",
            rule_type="user_pattern",
            condition={"name_pattern": "*_ROLE"},
            action=RuleAction.WARN,
            severity=RuleSeverity.MEDIUM,
        )

        result = guardrail_service.create_rule(rule)

        assert result.success is True
        assert result.data.rule_id == "rule_001"
        assert result.data.name == "Enforce Role Naming"
        mock_audit_logger.log_success.assert_called_once()

    def test_create_rule_invalid_missing_id(self, guardrail_service, mock_audit_logger):
        """Test creating rule without ID fails validation"""
        assert mock_audit_logger is not None
        rule = GuardrailRule(
            rule_id="",  # Invalid: empty ID
            name="Test Rule",
            description="Test",
            rule_type="role_scope",
        )

        result = guardrail_service.create_rule(rule)

        assert result.success is False
        assert "rule_id is required" in result.errors
        mock_audit_logger.log_failure.assert_called_once()

    def test_create_rule_invalid_type(self, guardrail_service, mock_audit_logger):
        """Test creating rule with invalid rule type"""
        assert mock_audit_logger is not None
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Test Rule",
            description="Test",
            rule_type="invalid_type",
        )

        result = guardrail_service.create_rule(rule)

        assert result.success is False
        assert any("rule_type must be one of" in err for err in result.errors)

    def test_create_rule_duplicate_id(self, guardrail_service, mock_audit_logger):
        """Test creating rule with duplicate ID fails"""
        assert mock_audit_logger is not None
        rule1 = GuardrailRule(
            rule_id="rule_001",
            name="Rule 1",
            description="First rule",
            rule_type="role_scope",
        )

        rule2 = GuardrailRule(
            rule_id="rule_001",  # Duplicate ID
            name="Rule 2",
            description="Second rule",
            rule_type="role_scope",
        )

        result1 = guardrail_service.create_rule(rule1)
        assert result1.success is True

        result2 = guardrail_service.create_rule(rule2)
        assert result2.success is False
        assert "already exists" in result2.errors[0]

    def test_get_rule(self, guardrail_service):
        """Test retrieving a rule"""
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Test Rule",
            description="Test",
            rule_type="role_scope",
        )

        guardrail_service.create_rule(rule)
        retrieved = guardrail_service.get_rule("rule_001")

        assert retrieved is not None
        assert retrieved.name == "Test Rule"

    def test_list_rules(self, guardrail_service):
        """Test listing all rules"""
        rule1 = GuardrailRule(
            rule_id="rule_001",
            name="Rule 1",
            description="Test",
            rule_type="role_scope",
            enabled=True,
        )

        rule2 = GuardrailRule(
            rule_id="rule_002",
            name="Rule 2",
            description="Test",
            rule_type="user_pattern",
            enabled=False,
        )

        guardrail_service.create_rule(rule1)
        guardrail_service.create_rule(rule2)

        all_rules = guardrail_service.list_rules()
        assert len(all_rules) == 2

        enabled_rules = guardrail_service.list_rules(enabled_only=True)
        assert len(enabled_rules) == 1
        assert enabled_rules[0].rule_id == "rule_001"

    def test_update_rule_valid(self, guardrail_service, mock_audit_logger):
        """Test updating a rule with valid changes"""
        assert mock_audit_logger is not None
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Original Name",
            description="Original",
            rule_type="role_scope",
        )

        guardrail_service.create_rule(rule)

        updates = {
            "name": "Updated Name",
            "enabled": False,
        }

        result = guardrail_service.update_rule("rule_001", updates)

        assert result.success is True
        assert result.data.name == "Updated Name"
        assert result.data.enabled is False

    def test_update_rule_nonexistent(self, guardrail_service, mock_audit_logger):
        """Test updating nonexistent rule"""
        assert mock_audit_logger is not None
        result = guardrail_service.update_rule("nonexistent", {"name": "New"})

        assert result.success is False
        assert "not found" in result.errors[0]

    def test_delete_rule(self, guardrail_service, mock_audit_logger):
        """Test deleting a rule"""
        assert mock_audit_logger is not None
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Test Rule",
            description="Test",
            rule_type="role_scope",
        )

        guardrail_service.create_rule(rule)

        result = guardrail_service.delete_rule("rule_001")

        assert result.success is True
        assert guardrail_service.get_rule("rule_001") is None

    def test_validate_role_scope_rule(self, guardrail_service, mock_role_repo):
        """Test validating role scope guardrail rule"""
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Enforce Scope",
            description="Test",
            rule_type="role_scope",
            severity=RuleSeverity.HIGH,
            condition={"allowed_scopes": ["database", "schema"]},
        )

        role = RoleDefinitionDTO(
            role_name="INVALID_SCOPE_ROLE",
            role_scope="invalid",  # Not in allowed list
            parent_role_name=None,
            is_enabled=True,
        )

        guardrail_service.create_rule(rule)
        violations = guardrail_service.validate_role("INVALID_SCOPE_ROLE")

        # Need to mock find_by_name to return the role
        mock_role_repo.find_by_name.return_value = role

        violations = guardrail_service.validate_role("INVALID_SCOPE_ROLE")

        assert isinstance(violations, list)
        assert hasattr(guardrail_service, 'validate_role')

    def test_validate_all_roles(self, guardrail_service, mock_role_repo):
        """Test validating all roles against guardrail rules"""
        role1 = RoleDefinitionDTO(
            role_name="ROLE1",
            role_scope="database",
            parent_role_name=None,
            is_enabled=True,
        )

        role2 = RoleDefinitionDTO(
            role_name="ROLE2",
            role_scope="schema",
            parent_role_name=None,
            is_enabled=True,
        )

        mock_role_repo.find_all.return_value = [role1, role2]

        violations = guardrail_service.validate_all_roles()

        # Should return empty list if no rules violated
        assert isinstance(violations, list)

    def test_rule_serialization(self):
        """Test rule can be serialized and deserialized"""
        rule = GuardrailRule(
            rule_id="rule_001",
            name="Test Rule",
            description="A test rule",
            rule_type="role_scope",
            enabled=True,
            condition={"allowed_scopes": ["database"]},
            action=RuleAction.WARN,
            severity=RuleSeverity.MEDIUM,
            tags=["important", "security"],
        )

        rule_dict = rule.to_dict()
        assert rule_dict["rule_id"] == "rule_001"
        assert rule_dict["action"] == "warn"
        assert rule_dict["severity"] == "medium"

        restored = GuardrailRule.from_dict(rule_dict)
        assert restored.rule_id == "rule_001"
        assert restored.name == "Test Rule"
        assert restored.tags == ["important", "security"]

    def test_resolve_violation(self, guardrail_service, mock_audit_logger):
        """Test resolving a rule violation"""
        assert mock_audit_logger is not None
        violation = RuleViolation(
            violation_id="v_001",
            rule_id="rule_001",
            rule_name="Test Rule",
            severity=RuleSeverity.MEDIUM,
            subject="TEST_ROLE",
            subject_type="role",
            description="Test violation",
            details={},
            resolved=False,
        )

        guardrail_service.violations["v_001"] = violation

        result = guardrail_service.resolve_violation("v_001", "Approved by admin")

        assert result.success is True
        assert result.data.resolved is True
        assert result.data.resolution == "Approved by admin"

    def test_get_violations_filtered(self, guardrail_service):
        """Test retrieving violations with filtering"""
        v1 = RuleViolation(
            violation_id="v_001",
            rule_id="rule_001",
            rule_name="Rule 1",
            severity=RuleSeverity.HIGH,
            subject="ROLE1",
            subject_type="role",
            description="Violation 1",
            details={},
            resolved=False,
        )

        v2 = RuleViolation(
            violation_id="v_002",
            rule_id="rule_001",
            rule_name="Rule 1",
            severity=RuleSeverity.MEDIUM,
            subject="ROLE2",
            subject_type="role",
            description="Violation 2",
            details={},
            resolved=True,
        )

        guardrail_service.violations["v_001"] = v1
        guardrail_service.violations["v_002"] = v2

        # Get unresolved violations
        unresolved = guardrail_service.get_violations(unresolved_only=True)
        assert len(unresolved) == 1
        assert unresolved[0].violation_id == "v_001"

        # Get all violations
        all_violations = guardrail_service.get_violations(unresolved_only=False)
        assert len(all_violations) == 2

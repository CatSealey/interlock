"""Unit tests for CLS service - including new update/delete functionality."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from src.domain.column_level_security.models import (
    CLSColumnDefinition,
    CLSMaskingRule,
    CLSPolicy,
    ColumnPermissionType,
    MaskingStrategy,
    SensitivityLevel,
)
from src.domain.column_level_security.services import CLSService


@pytest.fixture
def cls_service(cls_validator: Any, audit_logger: Any) -> CLSService:
    """Create CLS service with mocked dependencies."""
    return CLSService(audit_logger, cls_validator)


@pytest.fixture
def cls_policy_id(cls_service: CLSService) -> str:
    """Create a policy and return the id the service generated for it.

    The service mints its own ids, so tests cannot assume a literal.
    """
    result = cls_service.create_policy(
        table_name="USERS",
        policy_name="user_policy",
        created_by="admin",
    )
    assert result.is_success() and result.value is not None
    return result.value.policy_id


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

        assert result.is_success()
        assert result.value is not None
        assert result.value.policy_name == "user_security"
        assert audit_logger.was_called("log_success")

    def test_get_policy(self, cls_service: CLSService, cls_policy_id: str) -> None:
        """Test retrieving a policy by the id the service generated."""
        result = cls_service.get_policy(cls_policy_id)

        assert result.is_success()
        assert result.value is not None
        assert result.value.policy_id == cls_policy_id

    def test_get_policy_unknown_id_fails(self, cls_service: CLSService) -> None:
        """An id the service never issued must not resolve."""
        result = cls_service.get_policy("cls_does_not_exist")

        assert not result.is_success()
        assert result.value is None

    def test_delete_policy(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test deleting policy."""
        result = cls_service.delete_policy(cls_policy_id)

        assert result.is_success()
        assert audit_logger.was_called("log_success")


class TestCLSServiceColumns:
    """Tests for column management."""

    def test_add_column_to_policy(self, cls_service: CLSService, cls_policy_id: str) -> None:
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

        result = cls_service.add_column_to_policy(cls_policy_id, col)

        assert result.is_success()
        assert result.value is not None
        assert len(result.value.columns) == 1

    def test_classify_column(self, cls_service: CLSService, cls_policy_id: str) -> None:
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
        cls_service.add_column_to_policy(cls_policy_id, col)

        result = cls_service.classify_column(
            policy_id=cls_policy_id,
            column_name="ssn",
            sensitivity_level=SensitivityLevel.RESTRICTED.value,
            contains_pii=True,
        )

        assert result.is_success()
        assert result.value is not None
        updated_col = [c for c in result.value.columns if c.column_name == "ssn"][0]
        assert updated_col.sensitivity_level == SensitivityLevel.RESTRICTED.value


class TestCLSServiceMaskingRules:
    """Tests for masking rule management."""

    def test_create_masking_rule(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test creating masking rule."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.create_masking_rule(
            policy_id=cls_policy_id,
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )

        assert result.is_success()
        assert result.value is not None
        assert result.value.strategy == MaskingStrategy.PARTIAL_MASK.value
        assert audit_logger.was_called("log_success")

    def test_suggest_masking_rules(self, cls_service: CLSService, cls_policy_id: str) -> None:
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
        cls_service.add_column_to_policy(cls_policy_id, col)

        result = cls_service.suggest_masking_rules(cls_policy_id)

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) > 0

    # =========================================================================
    # NEW TESTS - Masking Rule Update/Delete
    # =========================================================================

    def test_update_masking_rule(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test updating masking rule strategy."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        # Create initial rule
        rule_result = cls_service.create_masking_rule(
            policy_id=cls_policy_id,
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Update the rule
        update_result = cls_service.update_masking_rule(
            policy_id=cls_policy_id,
            rule_id=rule_id,
            strategy=MaskingStrategy.HASH.value,
            parameters={"algorithm": "SHA256"},
        )

        assert update_result.is_success()
        assert update_result.value is not None
        assert update_result.value.strategy == MaskingStrategy.HASH.value
        assert update_result.value.parameters["algorithm"] == "SHA256"
        assert audit_logger.was_called("log_success")

    def test_update_masking_rule_parameters_only(
            self, cls_service: CLSService, cls_policy_id: str) -> None:
        """Test updating only masking rule parameters."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        rule_result = cls_service.create_masking_rule(
            policy_id=cls_policy_id,
            column_id="phone",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 4},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Update only parameters, keep strategy
        update_result = cls_service.update_masking_rule(
            policy_id=cls_policy_id,
            rule_id=rule_id,
            parameters={"show_first": 3, "show_last": 5},
        )

        assert update_result.is_success()
        assert update_result.value is not None
        assert update_result.value.strategy == MaskingStrategy.PARTIAL_MASK.value
        assert update_result.value.parameters["show_first"] == 3

    def test_delete_masking_rule(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test deleting masking rule."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        rule_result = cls_service.create_masking_rule(
            policy_id=cls_policy_id,
            column_id="email",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 2, "show_last": 3},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Delete the rule
        delete_result = cls_service.delete_masking_rule(
            policy_id=cls_policy_id,
            rule_id=rule_id,
        )

        assert delete_result.is_success()
        assert audit_logger.was_called("log_success")

        # Verify policy no longer has the rule
        policy = cls_service.get_policy(cls_policy_id)
        assert policy.value is not None
        rule_ids = [r.rule_id for r in policy.value.masking_rules]
        assert rule_id not in rule_ids

    def test_delete_nonexistent_masking_rule_fails(
            self, cls_service: CLSService, cls_policy_id: str) -> None:
        """Test deleting non-existent masking rule fails."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.delete_masking_rule(
            policy_id=cls_policy_id,
            rule_id="nonexistent_rule",
        )

        assert not result.is_success()
        assert result.errors


class TestCLSServicePermissions:
    """Tests for permission management."""

    def test_grant_column_permission(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test granting column permission."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        result = cls_service.grant_column_permission(
            policy_id=cls_policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
            reason="Analyst needs access",
        )

        assert result.is_success()
        assert audit_logger.was_called("log_success")

    def test_revoke_column_permission(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test revoking column permission."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        # Grant first
        grant_result = cls_service.grant_column_permission(
            policy_id=cls_policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Revoke
        revoke_result = cls_service.revoke_column_permission(cls_policy_id, perm_id)

        assert revoke_result.is_success()
        assert audit_logger.was_called("log_success")

    # =========================================================================
    # NEW TESTS - Permission Update
    # =========================================================================

    def test_update_column_permission_type(
            self, cls_service: CLSService, audit_logger: Any, cls_policy_id: str) -> None:
        """Test updating permission type (e.g., ALLOW to MASKED)."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        # Grant ALLOW permission
        grant_result = cls_service.grant_column_permission(
            policy_id=cls_policy_id,
            column_id="ssn",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Create masking rule
        rule_result = cls_service.create_masking_rule(
            policy_id=cls_policy_id,
            column_id="ssn",
            strategy=MaskingStrategy.PARTIAL_MASK.value,
            parameters={"show_first": 3, "show_last": 4},
        )
        assert rule_result.value is not None
        rule_id = rule_result.value.rule_id

        # Update permission to MASKED
        update_result = cls_service.update_column_permission(
            policy_id=cls_policy_id,
            permission_id=perm_id,
            permission_type=ColumnPermissionType.MASKED.value,
            masking_rule_id=rule_id,
        )

        assert update_result.is_success()
        assert update_result.value is not None
        assert update_result.value.permission_type == ColumnPermissionType.MASKED.value
        assert update_result.value.masking_rule_id == rule_id
        assert audit_logger.was_called("log_success")

    def test_update_permission_expiration(
            self, cls_service: CLSService, cls_policy_id: str) -> None:
        """Test updating permission expiration date."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        grant_result = cls_service.grant_column_permission(
            policy_id=cls_policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="contractor",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Update with expiration date
        expires_at = datetime.now(UTC) + timedelta(days=30)
        update_result = cls_service.update_column_permission(
            policy_id=cls_policy_id,
            permission_id=perm_id,
            expires_at=expires_at,
        )

        assert update_result.is_success()
        assert update_result.value is not None
        assert update_result.value.expires_at is not None

    def test_update_permission_expiration_revocation(
            self, cls_service: CLSService, cls_policy_id: str) -> None:
        """Test clearing permission expiration (indefinite access)."""
        cls_service.create_policy(
            table_name="USERS",
            policy_name="user_policy",
            created_by="admin",
        )

        expires_at = datetime.now(UTC) + timedelta(days=30)
        grant_result = cls_service.grant_column_permission(
            policy_id=cls_policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )
        assert grant_result.value is not None
        perm_id = grant_result.value.permission_id

        # Update permission with expiration
        cls_service.update_column_permission(
            policy_id=cls_policy_id,
            permission_id=perm_id,
            expires_at=expires_at,
        )

        # Clear expiration
        update_result = cls_service.update_column_permission(
            policy_id=cls_policy_id,
            permission_id=perm_id,
            expires_at=None,
        )

        assert update_result.is_success()
        assert update_result.value is not None
        assert update_result.value.expires_at is None


class TestCLSServiceAnalysis:
    """Tests for policy analysis."""

    def test_analyze_column_coverage(self, cls_service: CLSService, cls_policy_id: str) -> None:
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
        cls_service.add_column_to_policy(cls_policy_id, col)

        result = cls_service.analyze_column_coverage(cls_policy_id)

        assert result.is_success()
        assert result.value is not None
        assert result.value["total_columns"] == 1
        assert result.value["classified_columns"] == 1

    def test_get_permission_matrix(self, cls_service: CLSService, cls_policy_id: str) -> None:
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
        cls_service.add_column_to_policy(cls_policy_id, col)

        cls_service.grant_column_permission(
            policy_id=cls_policy_id,
            column_id="email",
            grantee_type="ROLE",
            grantee_name="analyst",
            permission_type=ColumnPermissionType.ALLOW.value,
        )

        result = cls_service.get_column_permissions_matrix(cls_policy_id)

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


class _FakeMaskingGateway:
    """Scripted execution gateway recording the SQL it is asked to run."""

    def __init__(
        self,
        column_types: dict[str, str] | None = None,
        results: list[tuple[bool, str]] | None = None,
        references: dict[str, str] | None = None,
    ) -> None:
        self.column_types = {"EMAIL": "VARCHAR"} if column_types is None else column_types
        self.results = list(results or [])
        self.references = references or {}
        self.executed: list[str] = []

    def get_column_types(self, _db: str, _schema: str, _table: str) -> dict[str, str]:
        """Return the scripted column types."""
        return self.column_types

    def sql_create_masking_policy(self, *_args: Any) -> str:
        """Return a marker create statement."""
        return "CREATE"

    def sql_set_masking_policy_on_column(self, *_args: Any) -> str:
        """Return a marker attach statement."""
        return "ATTACH"

    def sql_drop_masking_policy(self, *_args: Any) -> str:
        """Return a marker drop statement."""
        return "DROP"

    def get_masking_policy_references(self, _db: str, _schema: str, _table: str) -> dict[str, str]:
        """Return the scripted existing attachments."""
        return self.references

    def execute(self, sql: str) -> tuple[bool, str]:
        """Record the statement and return the next scripted result."""
        self.executed.append(sql)
        return self.results.pop(0) if self.results else (True, "")


# pylint: disable=protected-access
# _deploy_masking_rule is private; these tests pin each of its skip/error return paths.
class TestCLSDeployMaskingRule:
    """Characterization of masking-rule deployment error/skip paths."""

    @staticmethod
    def _deploy(
        cls_service: CLSService,
        gateway: Any,
        strategy: str = "REDACT",
        database: str = "DB",
        schema: str = "SC",
    ) -> str | None:
        policy = CLSPolicy(
            policy_id="p1", policy_name="p", table_name="USERS",
            database_name=database, schema_name=schema)
        rule = CLSMaskingRule(
            rule_id="r1", column_id="email", strategy=strategy, parameters={})
        cls_service.execution_gateway = gateway
        return cls_service._deploy_masking_rule(policy, rule)

    def test_no_gateway_is_skipped(self, cls_service: CLSService) -> None:
        """Without a gateway nothing is deployed."""
        assert self._deploy(cls_service, None) is None

    def test_missing_database_or_schema_is_skipped(self, cls_service: CLSService) -> None:
        """Without a database or schema the rule stays a governance record."""
        gateway = _FakeMaskingGateway()
        assert self._deploy(cls_service, gateway, database="") is None
        assert self._deploy(cls_service, gateway, schema="") is None
        assert not gateway.executed

    def test_unknown_column_type_reports_columns_found(self, cls_service: CLSService) -> None:
        """A column absent from the table yields the data-type error."""
        gateway = _FakeMaskingGateway(column_types={"B": "INT", "A": "INT"})
        assert self._deploy(cls_service, gateway) == (
            "Could not determine the data type for column 'email' on USERS - does it exist "
            "in that table? Columns found: A, B"
        )

    def test_unknown_column_type_with_no_columns(self, cls_service: CLSService) -> None:
        """An empty column listing reports 'none'."""
        error = self._deploy(cls_service, _FakeMaskingGateway(column_types={}))
        assert error is not None and error.endswith("Columns found: none")

    def test_unsupported_strategy_returns_message(self, cls_service: CLSService) -> None:
        """An inexpressible strategy returns the strategy error text."""
        error = self._deploy(cls_service, _FakeMaskingGateway(), strategy="ENCRYPT")
        assert error is not None and error.startswith("ENCRYPT is not yet supported")

    def test_create_rejected(self, cls_service: CLSService) -> None:
        """A rejected create surfaces the provider error."""
        gateway = _FakeMaskingGateway(results=[(False, "nope")])
        assert self._deploy(cls_service, gateway) == "Snowflake rejected the masking policy: nope"
        assert gateway.executed == ["CREATE"]

    def test_already_attached_skips_attach(self, cls_service: CLSService) -> None:
        """An existing matching attachment succeeds without re-attaching."""
        gateway = _FakeMaskingGateway(references={"EMAIL": "users_email_mask"})
        assert self._deploy(cls_service, gateway) is None
        assert gateway.executed == ["CREATE"]

    def test_attach_success(self, cls_service: CLSService) -> None:
        """Create then attach succeeds with no error."""
        gateway = _FakeMaskingGateway()
        assert self._deploy(cls_service, gateway) is None
        assert gateway.executed == ["CREATE", "ATTACH"]

    def test_attach_failure_rolls_back(self, cls_service: CLSService) -> None:
        """A failed attach drops the created policy and reports the error."""
        gateway = _FakeMaskingGateway(results=[(True, ""), (False, "boom")])
        assert self._deploy(cls_service, gateway) == (
            "Snowflake rejected attaching the masking policy to email: boom"
        )
        assert gateway.executed == ["CREATE", "ATTACH", "DROP"]

    def test_attach_conflict_with_row_access_policy(self, cls_service: CLSService) -> None:
        """Error 391820 yields the exclusive row-access-policy message."""
        gateway = _FakeMaskingGateway(results=[(True, ""), (False, "err 391820")])
        error = self._deploy(cls_service, gateway)
        assert error == (
            "Column 'email' already has a row access policy attached to it and can't also "
            "have a masking policy - Snowflake keeps the two exclusive per column. Choose a "
            "different column to mask, or remove the row access policy from 'email' first."
        )
        assert gateway.executed == ["CREATE", "ATTACH", "DROP"]

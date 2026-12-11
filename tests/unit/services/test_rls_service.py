"""Unit tests for RLS service"""

from typing import Any

import pytest

from src.domain.rls.contracts import RLSAssignmentDTO, RLSPolicyDTO
from src.domain.rls.services import RLSService
from src.domain.rls.validators import RLSValidator


class MockRLSPolicyRepository:
    """Mock policy repository for testing"""

    def __init__(self) -> None:
        self.policies: dict[str, RLSPolicyDTO] = {}

    def save(self, entity: RLSPolicyDTO) -> RLSPolicyDTO:
        """Save the policy entity."""
        self.policies[entity.policy_name] = entity
        return entity

    def find_all(self) -> list[RLSPolicyDTO]:
        """Return all policy entities."""
        return list(self.policies.values())

    def find_by_id(self, entity_id: str) -> RLSPolicyDTO | None:
        """Find a policy entity by its ID."""
        return self.policies.get(entity_id)

    def find_by_table(self, table_name: str) -> list[RLSPolicyDTO]:
        """Find all policy entities for a given table."""
        return [p for p in self.policies.values() if p.table_name == table_name]

    def delete(self, entity_id: str) -> bool:
        """Delete a policy entity by its ID."""
        if entity_id in self.policies:
            del self.policies[entity_id]
            return True
        return False


class MockRLSAssignmentRepository:
    """Mock assignment repository for testing"""

    def __init__(self) -> None:
        self.assignments: dict[str, RLSAssignmentDTO] = {}

    def save(self, entity: RLSAssignmentDTO) -> RLSAssignmentDTO:
        """Save the assignment entity."""
        self.assignments[entity.assignment_id] = entity
        return entity

    def find_all(self) -> list[RLSAssignmentDTO]:
        """Return all assignment entities."""
        return list(self.assignments.values())

    def find_by_policy(self, policy_name: str) -> list[RLSAssignmentDTO]:
        """Find all assignment entities for a given policy."""
        return [a for a in self.assignments.values() if a.policy_name == policy_name]

    def find_by_grantee(self, grantee_name: str) -> list[RLSAssignmentDTO]:
        """Find all assignment entities for a given grantee."""
        return [a for a in self.assignments.values() if a.grantee_name == grantee_name]

    def delete(self, entity_id: str) -> bool:
        """Delete an assignment entity by its ID."""
        if entity_id in self.assignments:
            del self.assignments[entity_id]
            return True
        return False


class MockAuditLogger:
    """Mock audit logger for testing"""

    def __init__(self) -> None:
        self.logs: list[dict[str, Any]] = []

    def log(
        self,
        action: str,
        target: str | None = None,
        details: dict[str, Any] | None = None,
        entity_type: str | None = None,
        entity_id: str | None = None,
        resource: str | None = None,
        reason: str | None = None,
        **kwargs: Any
    ) -> None:
        """Log a generic audit event.

        Accepts every AuditLogger keyword so it stays call-compatible; only
        action/target/details are asserted on by these tests.
        """
        del entity_type, entity_id, resource, reason, kwargs
        self.logs.append({"action": action, "target": target, "details": details})

    def log_success(
        self,
        action: str,
        target: str | None = None,
        details: dict[str, Any] | None = None,
        resource: str | None = None,
        **kwargs: Any
    ) -> None:
        """Log a successful audit event.

        Accepts every AuditLogger keyword so it stays call-compatible; only
        action/target/details are asserted on by these tests.
        """
        del resource, kwargs
        self.logs.append({
            "event": "success", "action": action, "target": target, "details": details,
        })

    def log_failure(
        self,
        action: str,
        target: str | None = None,
        errors: list[str] | None = None,
        resource: str | None = None,
        reason: str | None = None,
        **kwargs: Any
    ) -> None:
        """Log a failed audit event.

        Accepts every AuditLogger keyword so it stays call-compatible; only
        action/target/errors are asserted on by these tests.
        """
        del resource, reason, kwargs
        self.logs.append({
            "event": "failure", "action": action, "target": target, "errors": errors,
        })

    def get_recent(self, limit: int = 100) -> list[dict[str, Any]]:
        """Retrieve the most recent audit logs up to the specified limit."""
        return self.logs[-limit:]


class MockRLSExecutionGateway:
    """Mock execution gateway that hands back canned sample rows."""

    provider = "snowflake"

    def __init__(self, rows: list[dict[str, Any]] | None = None) -> None:
        self.rows = rows if rows is not None else []
        self.calls: list[tuple] = []

    def sample_rows(
        self, database_name: str, schema_name: str, table_name: str, limit: int = 50,
    ) -> list[dict[str, Any]]:
        """Return a sample of rows from the specified table."""
        self.calls.append((database_name, schema_name, table_name, limit))
        return self.rows[:limit]

    def get_column_types(
        self, database_name: str, schema_name: str, table_name: str,
    ) -> dict[str, str]:
        """Not exercised by these tests - kept for RLSExecutionGateway compatibility."""
        del database_name, schema_name, table_name
        return {}

    def sql_create_row_access_policy(
        self, database_name: str, schema_name: str, policy_name: str,
        columns: list[tuple], expression: str, comment: str = "",
    ) -> str:
        """Not exercised by these tests - kept for RLSExecutionGateway compatibility."""
        del database_name, schema_name, policy_name, columns, expression, comment
        return ""

    def sql_drop_row_access_policy(
        self, database_name: str, schema_name: str, policy_name: str,
    ) -> str:
        """Not exercised by these tests - kept for RLSExecutionGateway compatibility."""
        del database_name, schema_name, policy_name
        return ""

    def sql_add_row_access_policy_to_table(
        self, database_name: str, schema_name: str, table_name: str,
        policy_name: str, columns: list[str],
    ) -> str:
        """Not exercised by these tests - kept for RLSExecutionGateway compatibility."""
        del database_name, schema_name, table_name, policy_name, columns
        return ""

    def get_row_access_policy_references(
        self, database_name: str, schema_name: str, table_name: str,
    ) -> list[str]:
        """Not exercised by these tests - kept for RLSExecutionGateway compatibility."""
        del database_name, schema_name, table_name
        return []

    def execute(self, sql: str) -> tuple:
        """Not exercised by these tests - kept for RLSExecutionGateway compatibility."""
        del sql
        return True, ""


@pytest.fixture
def rls_service() -> RLSService:
    """Create RLS service with mocks"""
    return RLSService(
        policy_repository=MockRLSPolicyRepository(),
        assignment_repository=MockRLSAssignmentRepository(),
        validator=RLSValidator(),
        audit_logger=MockAuditLogger(),
    )


class TestRLSService:
    """Tests for RLSService"""

    def test_create_policy_success(self, rls_service: RLSService) -> None:
        """Test creating policy"""
        policy_dto = RLSPolicyDTO(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="current_role() != 'ADMIN'",
        )

        result = rls_service.create_policy(policy_dto)

        assert result.is_success()
        assert result.value is not None
        assert result.value.policy_name == "MASK_EMAIL"

    def test_create_invalid_policy_fails(self, rls_service: RLSService) -> None:
        """Test creating invalid policy fails"""
        policy_dto = RLSPolicyDTO(
            policy_name="",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        )

        result = rls_service.create_policy(policy_dto)

        assert not result.is_success()
        assert result.errors

    def test_get_all_policies(self, rls_service: RLSService) -> None:
        """Test retrieving all policies"""
        p1 = RLSPolicyDTO(
            policy_name="POLICY_1",
            table_name="TABLE_1",
            policy_type="MASKING",
            expression="true",
        )
        p2 = RLSPolicyDTO(
            policy_name="POLICY_2",
            table_name="TABLE_2",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        rls_service.create_policy(p1)
        rls_service.create_policy(p2)

        result = rls_service.get_all_policies()

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) == 2

    def test_assign_policy_success(self, rls_service: RLSService) -> None:
        """Test assigning policy"""
        # Create policy first
        policy_dto = RLSPolicyDTO(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        )
        rls_service.create_policy(policy_dto)

        # Assign it
        assignment_dto = RLSAssignmentDTO(
            assignment_id="",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        result = rls_service.assign_policy(assignment_dto)

        assert result.is_success()
        assert result.value is not None
        assert result.value.grantee_name == "john@company.com"

    def test_get_assignments_by_policy(self, rls_service: RLSService) -> None:
        """Test getting assignments for a policy"""
        # A policy must exist before it can be assigned
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        ))

        assignment_dto = RLSAssignmentDTO(
            assignment_id="assign_1",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        rls_service.assign_policy(assignment_dto)

        result = rls_service.get_assignments_by_policy("MASK_EMAIL")

        assert result.is_success()
        assert result.value is not None
        assert len(result.value) == 1

    def test_revoke_assignment(self, rls_service: RLSService) -> None:
        """Test revoking assignment"""
        # A policy must exist before it can be assigned
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        ))

        assignment_dto = RLSAssignmentDTO(
            assignment_id="assign_123",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        rls_service.assign_policy(assignment_dto)
        result = rls_service.revoke_assignment("assign_123")

        assert result.is_success()

    def test_preview_policy_returns_before_and_after(
            self, rls_service: RLSService) -> None:
        """Sampled rows split into visible vs. filtered under the policy expression."""
        gateway = MockRLSExecutionGateway(rows=[
            {"REGION": "US"}, {"REGION": "EU"}, {"REGION": "US"},
        ])
        rls_service.execution_gateway = gateway
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="REGION_RLS",
            table_name="ORDERS",
            policy_type="ROW_ACCESS",
            expression="REGION = 'US'",
            database_name="SALES_DB",
            schema_name="PUBLIC",
        ))

        result = rls_service.preview_policy("REGION_RLS")

        assert result.is_success()
        assert result.value is not None
        assert result.value["sample_rows"] == gateway.rows
        assert result.value["visible_rows"] == [{"REGION": "US"}, {"REGION": "US"}]
        assert result.value["diff"]["total_rows"] == 3
        assert result.value["diff"]["visible_rows"] == 2
        assert result.value["expression_supported"] is True
        assert gateway.calls == [("SALES_DB", "PUBLIC", "ORDERS", 50)]

    def test_preview_policy_flags_unsupported_expression(
            self, rls_service: RLSService) -> None:
        """An expression the evaluator can't parse should be flagged, not hidden."""
        gateway = MockRLSExecutionGateway(rows=[{"REGION": "US"}])
        rls_service.execution_gateway = gateway
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="COMPLEX_RLS",
            table_name="ORDERS",
            policy_type="ROW_ACCESS",
            expression="REGION IN ('US', 'EU')",
            database_name="SALES_DB",
            schema_name="PUBLIC",
        ))

        result = rls_service.preview_policy("COMPLEX_RLS")

        assert result.is_success()
        assert result.value is not None
        assert result.value["expression_supported"] is False

    def test_preview_policy_requires_row_access_type(
            self, rls_service: RLSService) -> None:
        """A masking policy has no rows to filter, so it can't be previewed this way."""
        rls_service.execution_gateway = MockRLSExecutionGateway()
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        ))

        result = rls_service.preview_policy("MASK_EMAIL")

        assert not result.is_success()

    def test_preview_policy_requires_database_and_schema(
            self, rls_service: RLSService) -> None:
        """A policy created before database/schema tracking has no table to sample."""
        rls_service.execution_gateway = MockRLSExecutionGateway()
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="LEGACY_RLS",
            table_name="ORDERS",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        ))
        # Simulate a legacy record with no database_name at all.
        legacy = rls_service.policy_repo.find_by_id("LEGACY_RLS")
        object.__setattr__(legacy, "database_name", None)

        result = rls_service.preview_policy("LEGACY_RLS")

        assert not result.is_success()

    def test_preview_policy_requires_execution_gateway(
            self, rls_service: RLSService) -> None:
        """Without a provider gateway there's nothing real to sample."""
        rls_service.create_policy(RLSPolicyDTO(
            policy_name="REGION_RLS",
            table_name="ORDERS",
            policy_type="ROW_ACCESS",
            expression="REGION = 'US'",
            database_name="SALES_DB",
            schema_name="PUBLIC",
        ))

        result = rls_service.preview_policy("REGION_RLS")

        assert not result.is_success()

    def test_preview_policy_missing_policy_fails(self, rls_service: RLSService) -> None:
        """Previewing a policy that doesn't exist should fail cleanly."""
        rls_service.execution_gateway = MockRLSExecutionGateway()

        result = rls_service.preview_policy("DOES_NOT_EXIST")

        assert not result.is_success()

    def test_audit_logging(self, rls_service: RLSService) -> None:
        """Test audit logging"""
        policy_dto = RLSPolicyDTO(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type="MASKING",
            expression="true",
        )

        rls_service.create_policy(policy_dto)
        logs = rls_service.audit_logger.get_recent()

        assert len(logs) > 0


class ScriptedDeployGateway(MockRLSExecutionGateway):
    """Gateway with scripted column types, execute results and attachments."""

    def __init__(
        self,
        column_types: dict[str, str] | None = None,
        results: list[tuple] | None = None,
        references: list[str] | None = None,
    ) -> None:
        super().__init__()
        self.column_types = {"REGION": "VARCHAR"} if column_types is None else column_types
        self.results = list(results or [])
        self.references = references or []
        self.executed: list[str] = []

    def get_column_types(
        self, database_name: str, schema_name: str, table_name: str,
    ) -> dict[str, str]:
        """Return the scripted column types."""
        del database_name, schema_name, table_name
        return self.column_types

    def sql_create_row_access_policy(self, *args: Any, **kwargs: Any) -> str:
        """Return a marker create statement."""
        del args, kwargs
        return "CREATE"

    def sql_add_row_access_policy_to_table(self, *args: Any, **kwargs: Any) -> str:
        """Return a marker attach statement."""
        del args, kwargs
        return "ATTACH"

    def sql_drop_row_access_policy(self, *args: Any, **kwargs: Any) -> str:
        """Return a marker drop statement."""
        del args, kwargs
        return "DROP"

    def get_row_access_policy_references(
        self, database_name: str, schema_name: str, table_name: str,
    ) -> list[str]:
        """Return the scripted existing attachments."""
        del database_name, schema_name, table_name
        return self.references

    def execute(self, sql: str) -> tuple:
        """Record the statement and return the next scripted result."""
        self.executed.append(sql)
        return self.results.pop(0) if self.results else (True, "")


def _row_access_dto(**overrides: Any) -> RLSPolicyDTO:
    """Build a ROW_ACCESS policy DTO targeting DB.SC.ORDERS."""
    fields: dict[str, Any] = {
        "policy_name": "REGION_RLS",
        "table_name": "ORDERS",
        "policy_type": "ROW_ACCESS",
        "expression": "region = 'EU'",
        "database_name": "DB",
        "schema_name": "SC",
        "columns_affected": ["region"],
    }
    fields.update(overrides)
    return RLSPolicyDTO(**fields)


# pylint: disable=protected-access
# _deploy_row_access_policy is private; these tests pin each of its skip/error return paths.
class TestDeployRowAccessPolicy:
    """Characterization of row access policy deployment error/skip paths."""

    @staticmethod
    def _deploy(
        service: RLSService, gateway: Any, **overrides: Any,
    ) -> str | None:
        service.execution_gateway = gateway
        return service._deploy_row_access_policy(_row_access_dto(**overrides))

    def test_no_gateway_is_skipped(self, rls_service: RLSService) -> None:
        """Without a gateway nothing is deployed."""
        assert self._deploy(rls_service, None) is None

    def test_missing_database_or_schema_is_skipped(self, rls_service: RLSService) -> None:
        """Without a database or schema the policy stays a governance record."""
        gateway = ScriptedDeployGateway()
        assert self._deploy(rls_service, gateway, database_name=None) is None
        assert self._deploy(rls_service, gateway, schema_name="") is None
        assert not gateway.executed

    def test_no_columns_is_skipped(self, rls_service: RLSService) -> None:
        """A policy with no referenced columns is not deployed."""
        gateway = ScriptedDeployGateway()
        assert self._deploy(rls_service, gateway, columns_affected=[]) is None
        assert self._deploy(rls_service, gateway, columns_affected=None) is None
        assert not gateway.executed

    def test_unreadable_table_reports_error(self, rls_service: RLSService) -> None:
        """An empty column listing reports the table could not be read."""
        error = self._deploy(rls_service, ScriptedDeployGateway(column_types={}))
        assert error == (
            "Could not read any columns for DB.SC.ORDERS - check the table exists and the "
            "connected role has privileges on it."
        )

    def test_unknown_column_reports_columns_found(self, rls_service: RLSService) -> None:
        """A referenced column missing from the table yields the data-type error."""
        gateway = ScriptedDeployGateway(column_types={"B": "INT", "A": "INT"})
        assert self._deploy(rls_service, gateway) == (
            "Could not determine the data type for column 'region' on ORDERS - does it exist "
            "in that table? Columns found: A, B"
        )

    def test_create_rejected(self, rls_service: RLSService) -> None:
        """A rejected create surfaces the provider error."""
        gateway = ScriptedDeployGateway(results=[(False, "nope")])
        assert self._deploy(rls_service, gateway) == "Snowflake rejected the policy: nope"
        assert gateway.executed == ["CREATE"]

    def test_already_attached_skips_attach(self, rls_service: RLSService) -> None:
        """An already-attached policy succeeds without re-attaching."""
        gateway = ScriptedDeployGateway(references=["REGION_RLS"])
        assert self._deploy(rls_service, gateway) is None
        assert gateway.executed == ["CREATE"]

    def test_attach_success(self, rls_service: RLSService) -> None:
        """Create then attach succeeds with no error."""
        gateway = ScriptedDeployGateway()
        assert self._deploy(rls_service, gateway) is None
        assert gateway.executed == ["CREATE", "ATTACH"]

    def test_attach_failure_rolls_back(self, rls_service: RLSService) -> None:
        """A failed attach drops the created policy and reports the error."""
        gateway = ScriptedDeployGateway(results=[(True, ""), (False, "boom")])
        assert self._deploy(rls_service, gateway) == (
            "Snowflake rejected attaching the policy to ORDERS: boom"
        )
        assert gateway.executed == ["CREATE", "ATTACH", "DROP"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

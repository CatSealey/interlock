"""Unit tests for RLS service"""

from typing import Any, Dict, List, Optional

import pytest
from src.domain.rls.services import RLSService
from src.domain.rls.validators import RLSValidator
from src.domain.rls.contracts import RLSPolicyDTO, RLSAssignmentDTO


class MockRLSPolicyRepository:
    """Mock policy repository for testing"""

    def __init__(self) -> None:
        self.policies: dict[str, RLSPolicyDTO] = {}

    def save(self, entity: RLSPolicyDTO) -> RLSPolicyDTO:
        self.policies[entity.policy_name] = entity
        return entity

    def find_all(self) -> List[RLSPolicyDTO]:
        return list(self.policies.values())

    def find_by_id(self, entity_id: str) -> Optional[RLSPolicyDTO]:
        return self.policies.get(entity_id)

    def find_by_table(self, table_name: str) -> List[RLSPolicyDTO]:
        return [p for p in self.policies.values() if p.table_name == table_name]

    def delete(self, entity_id: str) -> bool:
        if entity_id in self.policies:
            del self.policies[entity_id]
            return True
        return False


class MockRLSAssignmentRepository:
    """Mock assignment repository for testing"""

    def __init__(self) -> None:
        self.assignments: dict[str, RLSAssignmentDTO] = {}

    def save(self, entity: RLSAssignmentDTO) -> RLSAssignmentDTO:
        self.assignments[entity.assignment_id] = entity
        return entity

    def find_all(self) -> List[RLSAssignmentDTO]:
        return list(self.assignments.values())

    def find_by_policy(self, policy_name: str) -> List[RLSAssignmentDTO]:
        return [a for a in self.assignments.values() if a.policy_name == policy_name]

    def find_by_grantee(self, grantee_name: str) -> List[RLSAssignmentDTO]:
        return [a for a in self.assignments.values() if a.grantee_name == grantee_name]

    def delete(self, entity_id: str) -> bool:
        if entity_id in self.assignments:
            del self.assignments[entity_id]
            return True
        return False


class MockAuditLogger:
    """Mock audit logger"""

    def __init__(self) -> None:
        self.logs: list[dict[str, Any]] = []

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
        self.logs.append({"action": action, "target": target, "details": details})

    def log_success(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        resource: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        self.logs.append({"event": "success", "action": action, "target": target, "details": details})

    def log_failure(
        self,
        action: str,
        target: Optional[str] = None,
        errors: Optional[List[str]] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        self.logs.append({"event": "failure", "action": action, "target": target, "errors": errors})

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        return self.logs[-limit:]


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


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

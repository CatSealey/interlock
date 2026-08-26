"""Migration Repository - Plan and assessment persistence"""

from typing import Any, Dict, List, Optional
from src.domain.migration.contracts import MigrationRepository
from src.domain.migration.models import MigrationPlan, AssessmentResult, MigrationStatus
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class PlanRepositoryImpl(GenericJsonRepository[MigrationPlan], MigrationRepository):
    """Repository for storing and retrieving migration plans"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MIGRATION_PLANS")

    def _to_dict(self, entity: MigrationPlan) -> Dict[str, Any]:
        """Convert plan to dict"""
        return {
            "plan_id": entity.plan_id,
            "plan_name": entity.plan_name,
            "source_system": entity.source_system,
            "target_system": entity.target_system,
            "status": entity.status.value,
            "description": entity.description,
            "approval_status": entity.approval_status,
            "business_owner": entity.business_owner,
            "created_by": entity.created_by,
            "updated_by": entity.updated_by,
        }

    def _from_dict(self, data: Dict[str, Any]) -> MigrationPlan:
        """Convert dict to plan"""
        return MigrationPlan(
            plan_id=data["plan_id"],
            plan_name=data["plan_name"],
            source_system=data["source_system"],
            target_system=data["target_system"],
            status=MigrationStatus(data.get("status", "PENDING")),
            description=data.get("description"),
            approval_status=data.get("approval_status", "PENDING"),
            business_owner=data.get("business_owner"),
            created_by=data.get("created_by"),
            updated_by=data.get("updated_by"),
        )

    def _get_id(self, entity: MigrationPlan) -> str:
        """Extract ID (plan ID) from entity"""
        return entity.plan_id

    def find_by_name(self, plan_name: str) -> Optional[MigrationPlan]:
        """Find plan by name"""
        plans = self.find_all()
        for plan in plans:
            if plan.plan_name == plan_name:
                return plan
        return None

    def find_by_status(self, status: str) -> List[MigrationPlan]:
        """Find plans by status"""
        plans = self.find_all()
        return [p for p in plans if p.status.value == status]


class AssessmentRepositoryImpl(GenericJsonRepository[AssessmentResult], MigrationRepository):
    """Repository for storing and retrieving assessments"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MIGRATION_ASSESSMENTS")

    def _to_dict(self, entity: AssessmentResult) -> Dict[str, Any]:
        """Convert assessment to dict"""
        return {
            "assessment_id": entity.assessment_id,
            "migration_plan_id": entity.migration_plan_id,
            "total_account_roles": entity.total_account_roles,
            "total_database_roles": entity.total_database_roles,
            "total_user_assignments": entity.total_user_assignments,
            "total_findings": entity.total_findings,
            "status": entity.status,
        }

    def _from_dict(self, data: Dict[str, Any]) -> AssessmentResult:
        """Convert dict to assessment"""
        return AssessmentResult(
            assessment_id=data["assessment_id"],
            migration_plan_id=data["migration_plan_id"],
            total_account_roles=data.get("total_account_roles", 0),
            total_database_roles=data.get("total_database_roles", 0),
            total_user_assignments=data.get("total_user_assignments", 0),
            total_findings=data.get("total_findings", 0),
            status=data.get("status", "COMPLETED"),
        )

    def _get_id(self, entity: AssessmentResult) -> str:
        """Extract ID (assessment ID) from entity"""
        return entity.assessment_id

    def find_by_plan_id(self, plan_id: str) -> List[AssessmentResult]:
        """Find assessments by plan ID"""
        assessments = self.find_all()
        return [a for a in assessments if a.migration_plan_id == plan_id]

    def find_latest_by_plan(self, plan_id: str) -> Optional[AssessmentResult]:
        """Find latest assessment for plan"""
        assessments = self.find_by_plan_id(plan_id)
        if assessments:
            return sorted(assessments, key=lambda a: a.assessment_date, reverse=True)[0]
        return None

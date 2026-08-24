"""SoD Repository Implementations"""

from typing import List, Dict, Any
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.domain.sod.contracts import SoDConstraintDTO, SoDViolationDTO
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class SoDConstraintRepositoryImpl(GenericJsonRepository[SoDConstraintDTO]):
    """SoD Constraint Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "SOD_CONFLICT_RULES")

    def _to_dict(self, entity: SoDConstraintDTO) -> Dict[str, Any]:
        """Convert constraint DTO to dictionary"""
        return {
            'constraint_name': entity.constraint_name,
            'constraint_type': entity.constraint_type,
            'role_or_function_a': entity.role_or_function_a,
            'role_or_function_b': entity.role_or_function_b,
            'description': entity.description,
            'severity': entity.severity,
            'is_enabled': entity.is_enabled,
            'enforced_on': entity.enforced_on,
        }

    def _from_dict(self, data: Dict[str, Any]) -> SoDConstraintDTO:
        """Convert dictionary to constraint DTO"""
        return SoDConstraintDTO(
            constraint_name=data['constraint_name'],
            constraint_type=data['constraint_type'],
            role_or_function_a=data['role_or_function_a'],
            role_or_function_b=data['role_or_function_b'],
            description=data.get('description'),
            severity=data.get('severity', 'HIGH'),
            is_enabled=data.get('is_enabled', True),
            enforced_on=data.get('enforced_on'),
        )

    def _get_id(self, entity: SoDConstraintDTO) -> str:
        """Extract ID from constraint"""
        return entity.constraint_name

    def find_by_severity(self, severity: str) -> List[SoDConstraintDTO]:
        """Get constraints by severity level"""
        all_constraints = self.find_all()
        return [c for c in all_constraints if c.severity == severity]


class SoDViolationRepositoryImpl(GenericJsonRepository[SoDViolationDTO]):
    """SoD Violation Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "SOD_EXCEPTIONS")

    def _to_dict(self, entity: SoDViolationDTO) -> Dict[str, Any]:
        """Convert violation DTO to dictionary"""
        return {
            'violation_id': entity.violation_id,
            'constraint_name': entity.constraint_name,
            'user_or_role': entity.user_or_role,
            'violation_type': entity.violation_type,
            'role_a': entity.role_a,
            'role_b': entity.role_b,
            'severity': entity.severity,
            'is_resolved': entity.is_resolved,
            'resolution_notes': entity.resolution_notes,
        }

    def _from_dict(self, data: Dict[str, Any]) -> SoDViolationDTO:
        """Convert dictionary to violation DTO"""
        return SoDViolationDTO(
            violation_id=data['violation_id'],
            constraint_name=data['constraint_name'],
            user_or_role=data['user_or_role'],
            violation_type=data['violation_type'],
            role_a=data['role_a'],
            role_b=data['role_b'],
            severity=data['severity'],
            is_resolved=data.get('is_resolved', False),
            resolution_notes=data.get('resolution_notes'),
        )

    def _get_id(self, entity: SoDViolationDTO) -> str:
        """Extract ID from violation"""
        return entity.violation_id

    def find_by_constraint(self, constraint_name: str) -> List[SoDViolationDTO]:
        """Get violations for a constraint"""
        all_violations = self.find_all()
        return [v for v in all_violations if v.constraint_name == constraint_name]

    def find_unresolved(self) -> List[SoDViolationDTO]:
        """Get unresolved violations"""
        all_violations = self.find_all()
        return [v for v in all_violations if not v.is_resolved]

"""JSON-backed CLS policy persistence."""

from typing import Any, Dict
from src.domain.column_level_security.contracts import CLSPolicyRepository
from src.domain.column_level_security.models import CLSPolicy
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class CLSPolicyRepositoryImpl(GenericJsonRepository[CLSPolicy], CLSPolicyRepository):
    """JSON-backed repository for typed CLS policies."""
    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "CLS_POLICIES")

    def _to_dict(self, entity: CLSPolicy) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return entity.to_dict()

    def _from_dict(self, data: Dict[str, Any]) -> CLSPolicy:
        """Execute the from dict operation."""
        return CLSPolicy.from_dict(data)

    def _get_id(self, entity: CLSPolicy) -> str:
        """Execute the get id operation."""
        return entity.policy_id

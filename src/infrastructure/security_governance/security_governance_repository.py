"""Persistence adapters for security governance metadata."""

from typing import Any, Dict
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.domain.security_governance.models import PolicyReview, TagBinding


class TagBindingRepositoryImpl(GenericJsonRepository[TagBinding]):
    """Persistence adapter for tag binding metadata."""
    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "TAG_BINDINGS")

    def _to_dict(self, entity: TagBinding) -> Dict[str, Any]:
        """Convert a TagBinding entity to a dictionary for storage."""
        return entity.to_dict()

    def _from_dict(self, data: Dict[str, Any]) -> TagBinding:
        """Convert a dictionary from storage to a TagBinding entity."""
        return TagBinding(**data)

    def _get_id(self, entity: TagBinding) -> str:
        """Get the unique identifier for a TagBinding entity."""
        return entity.binding_id


class PolicyReviewRepositoryImpl(GenericJsonRepository[PolicyReview]):
    """Persistence adapter for policy review metadata."""
    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "POLICY_REVIEWS")

    def _to_dict(self, entity: PolicyReview) -> Dict[str, Any]:
        """Convert a PolicyReview entity to a dictionary for storage."""
        return entity.to_dict()

    def _from_dict(self, data: Dict[str, Any]) -> PolicyReview:
        """Convert a dictionary from storage to a PolicyReview entity."""
        return PolicyReview(**data)

    def _get_id(self, entity: PolicyReview) -> str:
        """Get the unique identifier for a PolicyReview entity."""
        return entity.review_id

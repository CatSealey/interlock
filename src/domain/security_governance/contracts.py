"""Repository contracts for security governance metadata."""

from typing import Protocol

from .models import PolicyReview, TagBinding


class TagBindingRepository(Protocol):
    """Persistence contract for tag bindings."""
    def save(self, entity: TagBinding) -> TagBinding:
        """Execute the save operation."""
        ...
    def find_all(self) -> list[TagBinding]:
        """Execute the find all operation."""
        ...
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        ...


class PolicyReviewRepository(Protocol):
    """Persistence contract for policy reviews."""
    def save(self, entity: PolicyReview) -> PolicyReview:
        """Execute the save operation."""
        ...
    def find_all(self) -> list[PolicyReview]:
        """Execute the find all operation."""
        ...
    def find_by_id(self, entity_id: str) -> PolicyReview | None:
        """Execute the find by id operation."""
        ...

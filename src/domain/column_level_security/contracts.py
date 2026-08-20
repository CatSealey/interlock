"""Persistence contract for CLS policies."""

from typing import List, Optional, Protocol
from .models import CLSPolicy


class CLSPolicyRepository(Protocol):
    """Persistence contract for CLS policies."""
    def save(self, entity: CLSPolicy) -> CLSPolicy:
        """Save a CLS policy to the repository."""
        ...

    def find_all(self) -> List[CLSPolicy]:
        """Return find all."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[CLSPolicy]:
        """Find a CLS policy by its ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a CLS policy by its ID. Returns True if deleted, False otherwise."""
        ...

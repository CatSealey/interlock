"""Typed security audit metadata contract."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Protocol
from uuid import uuid4


@dataclass(frozen=True)
class SecurityAuditEvent:
    """Immutable record of a security-relevant event in the system."""
    action: str
    actor: str
    resource: str
    status: str = "SUCCESS"
    severity: str = "INFO"
    details: Dict[str, Any] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return self.__dict__.copy()


class SecurityAuditRepository(Protocol):
    """Persistence contract for security audit events."""
    def save(self, entity: SecurityAuditEvent) -> SecurityAuditEvent:
        """Save a security audit event to the repository."""
        ...

    def find_all(self) -> List[SecurityAuditEvent]:
        """Return find all."""
        ...

    def find_by_resource(self, resource: str) -> List[SecurityAuditEvent]:
        """Return find by resource."""
        ...

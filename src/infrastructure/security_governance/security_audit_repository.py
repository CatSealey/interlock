"""JSON-backed repository for typed security audit events."""

from typing import Any

from src.domain.security_governance.audit import (
    SecurityAuditEvent,
    SecurityAuditRepository,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class SecurityAuditRepositoryImpl(
    GenericJsonRepository[SecurityAuditEvent], SecurityAuditRepository):
    """JSON-backed repository for typed security audit events."""
    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "SECURITY_AUDIT_LOG")

    def _to_dict(self, entity: SecurityAuditEvent) -> dict[str, Any]:
        """Execute the to dict operation."""
        return entity.to_dict()

    def _from_dict(self, data: dict[str, Any]) -> SecurityAuditEvent:
        """Execute the from dict operation."""
        return SecurityAuditEvent(**data)

    def _get_id(self, entity: SecurityAuditEvent) -> str:
        """Execute the get id operation."""
        return entity.event_id

    def find_by_resource(self, resource: str) -> list[SecurityAuditEvent]:
        """Return find by resource."""
        return [event for event in self.find_all() if event.resource == resource]

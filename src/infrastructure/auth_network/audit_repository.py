"""Audit Repository - Persistence for exported/staged audit events"""

from typing import Any, Dict
from src.domain.auth_network.contracts import AuditEventDTO, AuditRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class AuditRepositoryImpl(GenericJsonRepository[AuditEventDTO], AuditRepository):
    """Repository for audit event snapshots staged for SIEM export, backed by Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "AUTH_NETWORK_AUDIT_EVENTS")

    def _to_dict(self, entity: AuditEventDTO) -> Dict[str, Any]:
        """Convert audit event to dict for storage"""
        return {
            "audit_event_id": entity.audit_event_id,
            "timestamp": entity.timestamp,
            "category": entity.category,
            "event_name": entity.event_name,
            "actor": entity.actor,
            "client_ip": entity.client_ip,
            "session_id": entity.session_id,
            "severity": entity.severity,
            "details": entity.details,
        }

    def _from_dict(self, data: Dict[str, Any]) -> AuditEventDTO:
        """Convert dict to audit event DTO"""
        return AuditEventDTO(
            audit_event_id=str(data.get("audit_event_id", "")),
            timestamp=str(data.get("timestamp", "")),
            category=str(data.get("category", "")),
            event_name=str(data.get("event_name", "")),
            actor=str(data.get("actor", "")),
            client_ip=data.get("client_ip"),
            session_id=data.get("session_id"),
            severity=str(data.get("severity", "INFO")),
            details=data.get("details") or {},
        )

    def _get_id(self, entity: AuditEventDTO) -> str:
        """Extract ID from audit event"""
        return entity.audit_event_id

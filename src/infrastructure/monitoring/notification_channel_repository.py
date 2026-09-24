"""Notification channel + delivery-attempt repository, backed by JSON control-layer tables."""

from typing import Any, Dict, List, Optional
from src.domain.monitoring.contracts import (
    DeliveryAttemptDTO,
    NotificationChannelDTO,
    NotificationChannelRepository,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class _DeliveryAttemptStore(GenericJsonRepository[DeliveryAttemptDTO]):
    """Internal JSON store for delivery attempts, composed rather than inherited twice."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_NOTIFICATION_DELIVERY_ATTEMPTS")

    def _to_dict(self, entity: DeliveryAttemptDTO) -> Dict[str, Any]:
        """Convert delivery attempt to dict for storage."""
        return {
            "attempt_id": entity.attempt_id,
            "channel_id": entity.channel_id,
            "payload": entity.payload,
            "attempt_number": entity.attempt_number,
            "status": entity.status,
            "attempted_at": entity.attempted_at,
            "response_code": entity.response_code,
            "error_message": entity.error_message,
            "next_retry_at": entity.next_retry_at,
        }

    def _from_dict(self, data: Dict[str, Any]) -> DeliveryAttemptDTO:
        """Convert dict to delivery attempt DTO."""
        return DeliveryAttemptDTO(
            attempt_id=str(data.get("attempt_id", "")),
            channel_id=str(data.get("channel_id", "")),
            payload=str(data.get("payload", "")),
            attempt_number=int(data.get("attempt_number", 1) or 1),
            status=str(data.get("status", "DEAD_LETTER")),
            attempted_at=str(data.get("attempted_at", "")),
            response_code=data.get("response_code"),
            error_message=data.get("error_message"),
            next_retry_at=data.get("next_retry_at"),
        )

    def _get_id(self, entity: DeliveryAttemptDTO) -> str:
        """Extract ID from delivery attempt."""
        return entity.attempt_id


class NotificationChannelRepositoryImpl(
    GenericJsonRepository[NotificationChannelDTO], NotificationChannelRepository
):
    """Repository for notification channels and their delivery/DLQ log, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_NOTIFICATION_CHANNELS")
        self._attempts = _DeliveryAttemptStore(client)

    def _to_dict(self, entity: NotificationChannelDTO) -> Dict[str, Any]:
        """Convert notification channel to dict for storage."""
        return {
            "channel_id": entity.channel_id,
            "type": entity.type,
            "endpoint_url": entity.endpoint_url,
            "min_severity": entity.min_severity,
            "subscribed_categories": entity.subscribed_categories,
            "status": entity.status,
        }

    def _from_dict(self, data: Dict[str, Any]) -> NotificationChannelDTO:
        """Convert dict to notification channel DTO."""
        categories: List[str] = list(data.get("subscribed_categories") or [])
        return NotificationChannelDTO(
            channel_id=str(data.get("channel_id", "")),
            type=str(data.get("type", "")),
            endpoint_url=str(data.get("endpoint_url", "")),
            min_severity=str(data.get("min_severity", "MEDIUM")),
            subscribed_categories=categories,
            status=str(data.get("status", "ACTIVE")),
        )

    def _get_id(self, entity: NotificationChannelDTO) -> str:
        """Extract ID from notification channel."""
        return entity.channel_id

    def save_delivery_attempt(self, entity: DeliveryAttemptDTO) -> DeliveryAttemptDTO:
        """Persist a delivery attempt (retry/DLQ log entry)."""
        return self._attempts.save(entity)

    def find_delivery_attempts(self, channel_id: str) -> List[DeliveryAttemptDTO]:
        """Retrieve delivery attempts for a channel."""
        return [
            attempt for attempt in self._attempts.find_all()
            if attempt.channel_id == channel_id
        ]

    def find_delivery_attempt_by_id(self, attempt_id: str) -> Optional[DeliveryAttemptDTO]:
        """Retrieve a single delivery attempt by ID."""
        return self._attempts.find_by_id(attempt_id)

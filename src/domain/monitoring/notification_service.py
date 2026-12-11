"""Notification Service - channel management, routing, webhook delivery/DLQ.

See ``Documentation/Features/tabs/Monitoring/NOTIFICATIONS.md``.
"""

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.monitoring.contracts import (
    DeliveryAttemptDTO,
    NotificationChannelDTO,
    NotificationChannelRepository,
)
from src.domain.monitoring.validators import MonitoringValidator
from src.domain.monitoring.service_contracts import WebhookSenderProtocol


class NotificationService:
    """Service for notification channel management and webhook delivery.

    Single Responsibility: manage the channel catalog and route/deliver
    payloads with retry + dead-letter-queue semantics via ``WebhookSender``.
    """

    def __init__(
        self,
        channel_repository: NotificationChannelRepository,
        webhook_sender: WebhookSenderProtocol,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.channel_repo = channel_repository
        self.webhook_sender = webhook_sender
        self.audit = audit_logger

    def register_channel(
        self,
        channel_type: str,
        endpoint_url: str,
        min_severity: str,
        subscribed_categories: List[str],
    ) -> Result[NotificationChannelDTO]:
        """Validate and persist a new notification channel."""
        errors = MonitoringValidator.validate_notification_channel(
            endpoint_url, min_severity, subscribed_categories
        )
        if errors:
            self.audit.log_failure("REGISTER_NOTIFICATION_CHANNEL", endpoint_url, errors)
            return Result[NotificationChannelDTO](success=False, errors=errors)

        channel = NotificationChannelDTO(
            channel_id=f"CH-{uuid.uuid4().hex[:8].upper()}",
            type=channel_type,
            endpoint_url=endpoint_url,
            min_severity=min_severity.upper(),
            subscribed_categories=subscribed_categories,
            status="ACTIVE",
        )
        self.channel_repo.save(channel)
        self.audit.log_success("REGISTER_NOTIFICATION_CHANNEL", channel.channel_id)
        return Result[NotificationChannelDTO](success=True, value=channel)

    def list_channels(self) -> Result[List[NotificationChannelDTO]]:
        """Return all registered notification channels."""
        return Result[List[NotificationChannelDTO]](
            success=True, value=self.channel_repo.find_all()
        )

    def route_and_deliver(
        self, category: str, severity: str, message: Dict[str, Any]
    ) -> Result[List[DeliveryAttemptDTO]]:
        """NOTIFICATIONS.md 3.2: route a notification to every matching active channel."""
        matching_channels = [
            channel
            for channel in self.channel_repo.find_all()
            if channel.status == "ACTIVE"
            and category in channel.subscribed_categories
            and MonitoringValidator.triage_severity(severity)
            <= MonitoringValidator.triage_severity(channel.min_severity)
        ]

        attempts: List[DeliveryAttemptDTO] = []
        for channel in matching_channels:
            attempts.append(self._deliver_to_channel(channel, message))

        self.audit.log_success(
            "ROUTE_AND_DELIVER", category,
            {"channel_count": len(matching_channels), "severity": severity},
        )
        return Result[List[DeliveryAttemptDTO]](success=True, value=attempts)

    def test_channel(self, channel_id: str) -> Result[DeliveryAttemptDTO]:
        """NOTIFICATIONS.md 2/architecture: send a one-off test message to a channel."""
        channel = self.channel_repo.find_by_id(channel_id)
        if channel is None:
            error_msg = f"Notification channel {channel_id} not found"
            self.audit.log_failure("TEST_NOTIFICATION_CHANNEL", channel_id, [error_msg])
            return Result[DeliveryAttemptDTO](success=False, errors=[error_msg])

        attempt = self._deliver_to_channel(
            channel, {"category": "TEST", "message": "InterLock test notification"}
        )
        if attempt.status != "DELIVERED":
            self.audit.log_failure(
                "TEST_NOTIFICATION_CHANNEL", channel_id, [attempt.error_message or "failed"]
            )
            return Result[DeliveryAttemptDTO](
                success=False, value=attempt, errors=[attempt.error_message or "failed"]
            )

        self.audit.log_success("TEST_NOTIFICATION_CHANNEL", channel_id)
        return Result[DeliveryAttemptDTO](success=True, value=attempt)

    def _deliver_to_channel(
        self, channel: NotificationChannelDTO, payload: Dict[str, Any]
    ) -> DeliveryAttemptDTO:
        """Send one payload to a channel via WebhookSender and persist the DLQ record."""
        try:
            outcome = self.webhook_sender.send(channel.endpoint_url, payload)
        except AppError as e:
            outcome = None
            delivery_error = str(e)
        else:
            delivery_error = outcome.error_message

        attempt = DeliveryAttemptDTO(
            attempt_id=f"ATT-{uuid.uuid4().hex[:10].upper()}",
            channel_id=channel.channel_id,
            payload=json.dumps(payload),
            attempt_number=outcome.attempt_number if outcome else 1,
            status="DELIVERED" if outcome and outcome.success else "DEAD_LETTER",
            attempted_at=datetime.now(timezone.utc).isoformat(),
            response_code=outcome.response_code if outcome else None,
            error_message=delivery_error,
            next_retry_at=None,
        )
        self.channel_repo.save_delivery_attempt(attempt)
        return attempt

    def get_delivery_log(self, channel_id: str) -> Result[List[DeliveryAttemptDTO]]:
        """Return the delivery/DLQ log for one channel."""
        return Result[List[DeliveryAttemptDTO]](
            success=True, value=self.channel_repo.find_delivery_attempts(channel_id)
        )

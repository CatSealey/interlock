"""Notification Service - Manages alerts and notifications"""

from typing import Any, Dict, List
from uuid import uuid4


class NotificationService:
    """Service for managing notifications and alerts."""

    def __init__(self, audit_logger: Any) -> None:
        """Initialize the component."""
        self.audit_logger = audit_logger
        self._notifications: List[Dict[str, Any]] = []

    def send_notification(
        self,
        recipient: str,
        message: str,
        notification_type: str,
        priority: str = "normal",
    ) -> bool:
        """Send a notification to a recipient."""
        self._notifications.append({
            "id": str(uuid4()),
            "recipient": recipient,
            "message": message,
            "notification_type": notification_type,
            "priority": priority,
            "read": False,
        })
        return True

    def get_notifications(self, user: str, unread_only: bool = False) -> List[Dict[str, Any]]:
        """Retrieve notifications for a user."""
        return [
            notification.copy()
            for notification in self._notifications
            if notification["recipient"] == user
            and (not unread_only or not notification["read"])
        ]

    def mark_as_read(self, notification_id: str) -> bool:
        """Mark a notification as read."""
        for notification in self._notifications:
            if notification["id"] == notification_id:
                notification["read"] = True
                return True
        return False

    def send_alert(
        self,
        alert_type: str,
        severity: str,
        message: str,
        recipients: List[str],
    ) -> bool:
        """Send an alert to multiple recipients."""
        for recipient in recipients:
            self.send_notification(recipient, message, alert_type, severity)
        return True

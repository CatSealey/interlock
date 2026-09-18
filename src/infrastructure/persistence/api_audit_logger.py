"""API Audit Logger - Track governance actions for FastAPI"""

from typing import Any, Dict, Optional, List
from datetime import datetime
import logging
from src.domain.core.contracts import AuditLogger

logger = logging.getLogger(__name__)


class APIAuditLogger(AuditLogger):
    """Audit logger for FastAPI that logs to stdout and can be extended to database"""

    def __init__(self, namespace: str = "interlock") -> None:
        """Initialize the component."""
        self.namespace = namespace
        self.logger = logger
        self._recent_events: List[Dict[str, Any]] = []

    def log(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log an action"""
        final_target = target or resource or entity_id
        final_details: Dict[str, Any] = details or {}
        if reason:
            final_details['reason'] = reason
        if entity_type:
            final_details['entity_type'] = entity_type
        final_details.update(kwargs)

        event = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'target': final_target,
            'details': final_details,
            'status': 'UNKNOWN',
        }
        self._recent_events.append(event)
        # Keep only last 1000 events in memory
        if len(self._recent_events) > 1000:
            self._recent_events = self._recent_events[-1000:]

        self.logger.info(
            '[AUDIT] Action: %s, Target: %s, Status: UNKNOWN', action, final_target,
            extra=event
        )

    def log_success(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        resource: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log successful action"""
        final_target = target or resource
        final_details: Dict[str, Any] = details or {}
        final_details.update(kwargs)

        event = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'target': final_target,
            'details': final_details,
            'status': 'SUCCESS',
        }
        self._recent_events.append(event)
        # Keep only last 1000 events in memory
        if len(self._recent_events) > 1000:
            self._recent_events = self._recent_events[-1000:]

        self.logger.info(
            '[AUDIT] Action: %s, Target: %s, Status: SUCCESS', action, final_target,
            extra=event
        )

    def log_failure(
        self,
        action: str,
        target: Optional[str] = None,
        errors: Optional[List[str]] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log failed action"""
        final_target = target or resource
        final_details: Dict[str, Any] = {}
        if errors:
            final_details['errors'] = errors
        if reason:
            final_details['reason'] = reason
        final_details.update(kwargs)

        event = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'target': final_target,
            'details': final_details,
            'status': 'FAILURE',
        }
        self._recent_events.append(event)
        # Keep only last 1000 events in memory
        if len(self._recent_events) > 1000:
            self._recent_events = self._recent_events[-1000:]

        self.logger.error(
            '[AUDIT] Action: %s, Target: %s, Status: FAILURE', action, final_target,
            extra=event
        )

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent audit events"""
        return self._recent_events[-limit:] if limit > 0 else self._recent_events

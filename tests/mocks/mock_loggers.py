"""Mock logger implementations for testing."""

from typing import Any, Dict, List, Optional
from tests.mocks.base_mock import BaseMock


class MockAuditLogger(BaseMock):
    """Mock implementation of AuditLogger following SOLID principles."""

    def __init__(self) -> None:
        super().__init__()
        self.success_logs: List[Dict[str, Any]] = []
        self.failure_logs: List[Dict[str, Any]] = []

    def log_success(self, action: str, resource: str, details: Optional[str] = None) -> None:
        """Log successful action."""
        self.record_call("log_success", action, resource, details)
        self.record_log("success", action, resource, details)
        self.success_logs.append({"action": action, "resource": resource, "details": details})

    def log_failure(self, action: str, resource: str, reason: Optional[str] = None) -> None:
        """Log failed action."""
        self.record_call("log_failure", action, resource, reason)
        self.record_log("failure", action, resource, reason)
        self.failure_logs.append({"action": action, "resource": resource, "reason": reason})

    def log(self, action: str, resource: str, details: Optional[str] = None) -> None:
        """Generic log method."""
        self.record_call("log", action, resource, details)
        self.record_log("generic", action, resource, details)

    def get_recent(self, limit: int = 10) -> List[Any]:
        """Get recent logs."""
        return self.logs[-limit:] if limit else self.logs

    def reset(self) -> None:
        """Reset mock state."""
        super().reset()
        self.success_logs.clear()
        self.failure_logs.clear()

    def get_success_count(self) -> int:
        """Get number of successful logs."""
        return len(self.success_logs)

    def get_failure_count(self) -> int:
        """Get number of failed logs."""
        return len(self.failure_logs)


class MockDatabaseAuditLogger(BaseMock):
    """Mock implementation of DatabaseAuditLogger."""

    def __init__(self, db: Optional[Any] = None, workspace_id: int = 1) -> None:
        super().__init__()
        self.db = db
        self.workspace_id = workspace_id
        self.success_logs: List[Dict[str, Any]] = []
        self.failure_logs: List[Dict[str, Any]] = []

    def log_success(self, action: str, resource: str, details: Optional[str] = None) -> None:
        """Log successful action to database."""
        self.record_call("log_success", action, resource, details)
        self.success_logs.append({
            "action": action,
            "resource": resource,
            "details": details,
            "workspace_id": self.workspace_id,
        })

    def log_failure(self, action: str, resource: str, reason: Optional[str] = None) -> None:
        """Log failed action to database."""
        self.record_call("log_failure", action, resource, reason)
        self.failure_logs.append({
            "action": action,
            "resource": resource,
            "reason": reason,
            "workspace_id": self.workspace_id,
        })

    def reset(self) -> None:
        """Reset mock state."""
        super().reset()
        self.success_logs.clear()
        self.failure_logs.clear()

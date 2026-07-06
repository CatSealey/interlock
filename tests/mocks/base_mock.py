"""Base mock class following OOP/SOLID principles."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple


class BaseMock(ABC):
    """Abstract base class for all mocks - ensures consistent interface."""

    def __init__(self) -> None:
        self.logs: List[Tuple[str, ...]] = []
        self.calls: List[str] = []
        self._call_count: Dict[str, int] = {}

    @abstractmethod
    def reset(self) -> None:
        """Reset mock state - must be implemented by subclasses."""
        self.logs.clear()
        self.calls.clear()
        self._call_count.clear()

    def record_call(self, method_name: str, *args: Any, **kwargs: Any) -> None:
        """Record a method call for verification."""
        self.calls.append(method_name)
        self._call_count[method_name] = self._call_count.get(method_name, 0) + 1

    def get_call_count(self, method_name: str) -> int:
        """Get number of times a method was called."""
        return self._call_count.get(method_name, 0)

    def was_called(self, method_name: str) -> bool:
        """Check if a method was called."""
        return method_name in self.calls

    def record_log(self, log_level: str, *args: Any) -> None:
        """Record a log entry."""
        self.logs.append((log_level, *args))

    def get_logs(self, level: Optional[str] = None) -> List[Tuple[str, ...]]:
        """Get logs, optionally filtered by level."""
        if level is None:
            return self.logs
        return [log for log in self.logs if log[0] == level]

    def assert_called(self, method_name: str) -> None:
        """Assert a method was called."""
        assert self.was_called(method_name), f"Method {method_name} was not called"

    def assert_not_called(self, method_name: str) -> None:
        """Assert a method was NOT called."""
        assert not self.was_called(method_name), f"Method {method_name} was called"

    def assert_call_count(self, method_name: str, count: int) -> None:
        """Assert a method was called exactly N times."""
        actual = self.get_call_count(method_name)
        assert actual == count, f"Expected {method_name} to be called {count} times, got {actual}"

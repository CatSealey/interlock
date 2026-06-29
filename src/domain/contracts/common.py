"""Common interfaces/protocols (contracts) used across the application"""

from typing import Protocol, TypeVar, Generic, List, Optional, Any
from dataclasses import dataclass

T = TypeVar('T')


# ============================================================================
# RESULT TYPE (for error handling)
# ============================================================================

@dataclass(frozen=True)
class Result(Generic[T]):
    """Result type for operation outcomes - Success or Failure"""
    success: bool
    value: Optional[T] = None
    errors: Optional[List[str]] = None

    @staticmethod
    def ok(value: T) -> 'Result[T]':
        """Create successful result"""
        return Result(success=True, value=value, errors=None)

    @staticmethod
    def fail(errors: List[str]) -> 'Result':
        """Create failed result"""
        return Result(success=False, value=None, errors=errors)

    def is_success(self) -> bool:
        return self.success

    def is_failure(self) -> bool:
        return not self.success

    @property
    def error_message(self) -> str:
        return " | ".join(self.errors or [])


# ============================================================================
# REPOSITORY PATTERN
# ============================================================================

class Repository(Protocol[T]):
    """Generic repository contract for data persistence"""

    def save(self, entity: T) -> T:
        """Persist entity and return saved version"""
        ...

    def find_all(self) -> List[T]:
        """Retrieve all entities"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieve entity by ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID"""
        ...


# ============================================================================
# GATEWAY PATTERN
# ============================================================================

class Gateway(Protocol):
    """Contract for external system integration (Snowflake, APIs, etc.)"""

    def health_check(self) -> bool:
        """Check if service is available"""
        ...

    def is_available(self) -> bool:
        """Check availability"""
        ...


class SnowflakeGateway(Protocol):
    """Contract for Snowflake operations"""

    def execute_sql(self, sql: str) -> List[dict]:
        """Execute SQL and return results"""
        ...

    def execute_sql_collect(self, sql: str) -> Any:
        """Execute SQL and collect results"""
        ...


# ============================================================================
# AUDIT SERVICE
# ============================================================================

class AuditLogger(Protocol):
    """Contract for audit logging"""

    def log(self, action: str, target: str, details: dict) -> None:
        """Log an action"""
        ...

    def log_success(self, action: str, target: str, details: dict = None) -> None:
        """Log successful action"""
        ...

    def log_failure(self, action: str, target: str, errors: List[str]) -> None:
        """Log failed action"""
        ...

    def get_recent(self, limit: int = 100) -> List[dict]:
        """Get recent audit events"""
        ...


# ============================================================================
# VALIDATOR
# ============================================================================

class Validator(Protocol[T]):
    """Contract for entity validation"""

    def validate(self, entity: T) -> List[str]:
        """Validate entity, return list of errors (empty if valid)"""
        ...


# ============================================================================
# SERVICE
# ============================================================================

class Service(Protocol[T]):
    """Generic service contract"""

    def create(self, entity: T) -> Result[T]:
        """Create new entity"""
        ...

    def update(self, entity_id: str, updates: dict) -> Result[T]:
        """Update entity"""
        ...

    def delete(self, entity_id: str) -> Result[bool]:
        """Delete entity"""
        ...

    def get_all(self) -> List[T]:
        """Get all entities"""
        ...

    def get_by_id(self, entity_id: str) -> Optional[T]:
        """Get entity by ID"""
        ...

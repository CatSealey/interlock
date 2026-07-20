"""Core domain interfaces, contracts, and exceptions"""

from .contracts import (
    Result,
    Repository,
    Gateway,
    SnowflakeGateway,
    AuditLogger,
    Validator,
    Service,
)
from .exceptions import (
    DomainException,
    ValidationError,
    NotFoundError,
    ConflictError,
)

__all__ = [
    'Result',
    'Repository',
    'Gateway',
    'SnowflakeGateway',
    'AuditLogger',
    'Validator',
    'Service',
    'DomainException',
    'ValidationError',
    'NotFoundError',
    'ConflictError',
]

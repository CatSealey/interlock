"""Core domain exceptions"""


class DomainException(Exception):
    """Base exception for domain layer errors"""
    pass


class ValidationError(DomainException):
    """Raised when validation of a domain entity fails"""
    pass


class NotFoundError(DomainException):
    """Raised when a requested entity is not found"""
    pass


class ConflictError(DomainException):
    """Raised when an operation conflicts with existing state"""
    pass

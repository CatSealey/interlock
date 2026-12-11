"""Centralised application exception hierarchy.

Every error the application raises deliberately derives from :class:`AppError`,
which carries the three things a caller at any boundary needs: an HTTP
``status_code``, a machine-readable ``error_code`` for clients to branch on, and
a human-readable ``message``. ``details`` carries structured context (field
names, resource identifiers, driver error numbers) without stuffing it into the
message string.

The layering contract this file underpins:

* **Infrastructure** catches driver/IO exceptions and translates them into the
  subclasses below with ``raise ... from err``, so the original traceback is
  never lost.
* **Domain** raises the business-rule subclasses directly. It never catches
  ``Exception``; an unexpected error there is a bug and should surface.
* **API** does not catch these at all. ``src.api.error_handlers`` renders any
  ``AppError`` into the standard JSON envelope centrally.

Only the top-level framework handler is permitted a broad catch, and it treats
anything that is not an ``AppError`` as an unexpected 500.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, Optional


# ============================================================================
# BASE
# ============================================================================

class AppError(Exception):
    """Base class for every deliberately raised application error.

    Subclasses set the class-level defaults; instances may override any of them
    per raise site. Instantiating with no arguments yields the subclass's
    default message, so ``raise ResourceNotFoundError`` is always safe.
    """

    status_code: int = 500
    error_code: str = "INTERNAL_SERVER_ERROR"
    message: str = "An unexpected error occurred."

    def __init__(
        self,
        message: Optional[str] = None,
        *,
        details: Optional[Mapping[str, Any]] = None,
        status_code: Optional[int] = None,
        error_code: Optional[str] = None,
    ) -> None:
        """Initialise the error, falling back to the subclass defaults."""
        self.message = message or type(self).message
        self.details: Dict[str, Any] = dict(details) if details else {}
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """The wire representation used by the framework error handlers."""
        return {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "details": self.details,
            }
        }

    def __repr__(self) -> str:
        """Return repr."""
        return (
            f"{type(self).__name__}(error_code={self.error_code!r}, "
            f"status_code={self.status_code}, message={self.message!r})"
        )


# ============================================================================
# CLIENT ERRORS (4xx) - the caller can act on these
# ============================================================================

class ValidationError(AppError):
    """Input or entity state failed validation."""

    status_code = 422
    error_code = "VALIDATION_ERROR"
    message = "The request failed validation."

    def __init__(
        self,
        message: Optional[str] = None,
        *,
        errors: Optional[Iterable[str]] = None,
        field: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Accept a list of validation messages and/or an offending field."""
        merged: Dict[str, Any] = dict(details) if details else {}
        collected = list(errors) if errors else []
        if collected:
            merged.setdefault("errors", collected)
        if field:
            merged.setdefault("field", field)
        # A single collected message makes a far better summary than the default.
        if message is None and len(collected) == 1:
            message = collected[0]
        super().__init__(message, details=merged, **kwargs)


class PolicyValidationError(ValidationError):
    """A governance policy definition is internally inconsistent or unsafe.

    Distinct from :class:`ValidationError` so clients can tell "you typed the
    request wrong" apart from "the policy you described would not be safe to
    apply" - the latter is usually shown in a policy editor, not a form field.
    """

    error_code = "POLICY_VALIDATION_FAILED"
    message = "The policy definition is not valid."

    def __init__(
        self,
        message: Optional[str] = None,
        *,
        policy_type: Optional[str] = None,
        policy_id: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Initialise, recording which policy was rejected."""
        merged: Dict[str, Any] = dict(details) if details else {}
        if policy_type:
            merged.setdefault("policy_type", policy_type)
        if policy_id:
            merged.setdefault("policy_id", policy_id)
        super().__init__(message, details=merged, **kwargs)


class ResourceNotFoundError(AppError):
    """A requested resource does not exist."""

    status_code = 404
    error_code = "RESOURCE_NOT_FOUND"
    message = "The requested resource was not found."

    def __init__(
        self,
        resource_type: Optional[str] = None,
        identifier: Optional[str] = None,
        *,
        message: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Build a message from the resource type and identifier when given."""
        merged: Dict[str, Any] = dict(details) if details else {}
        if resource_type:
            merged.setdefault("resource_type", resource_type)
        if identifier:
            merged.setdefault("identifier", identifier)
        if message is None and resource_type:
            message = (
                f"{resource_type} '{identifier}' was not found."
                if identifier
                else f"{resource_type} was not found."
            )
        super().__init__(message, details=merged, **kwargs)


class ConflictError(AppError):
    """The operation conflicts with the current state of the resource."""

    status_code = 409
    error_code = "CONFLICT"
    message = "The operation conflicts with the current state."


class AlreadyExistsError(ConflictError):
    """Creation was attempted for a resource that already exists."""

    error_code = "ALREADY_EXISTS"
    message = "The resource already exists."


class AuthenticationError(AppError):
    """The caller's credentials are missing, invalid, or expired."""

    status_code = 401
    error_code = "AUTHENTICATION_FAILED"
    message = "Authentication is required or has expired."


class AuthorizationError(AppError):
    """The caller is authenticated but lacks the privilege for this action."""

    status_code = 403
    error_code = "NOT_AUTHORIZED"
    message = "You do not have permission to perform this action."


class GovernanceViolationError(AppError):
    """A governance guardrail refuses the operation.

    Raised where the platform is deliberately blocking an otherwise valid
    request - separation-of-duties conflicts, SCIM-managed identities being
    edited by hand, break-glass required. The 403 signals "not allowed", and
    the ``error_code`` lets the UI offer the right escape hatch.
    """

    status_code = 403
    error_code = "GOVERNANCE_VIOLATION"
    message = "This operation is blocked by a governance guardrail."

    def __init__(
        self,
        message: Optional[str] = None,
        *,
        guardrail: Optional[str] = None,
        remediation: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Initialise, naming the guardrail and how to proceed legitimately."""
        merged: Dict[str, Any] = dict(details) if details else {}
        if guardrail:
            merged.setdefault("guardrail", guardrail)
        if remediation:
            merged.setdefault("remediation", remediation)
        super().__init__(message, details=merged, **kwargs)


# ============================================================================
# SERVER / INFRASTRUCTURE ERRORS (5xx) - the caller cannot fix these
# ============================================================================

class InfrastructureError(AppError):
    """Base for failures in a dependency the application does not control."""

    status_code = 502
    error_code = "INFRASTRUCTURE_ERROR"
    message = "A downstream dependency failed."


class DatabaseError(InfrastructureError):
    """A database operation failed for a reason the caller cannot fix."""

    status_code = 502
    error_code = "DATABASE_ERROR"
    message = "The database operation failed."

    def __init__(
        self,
        message: Optional[str] = None,
        *,
        operation: Optional[str] = None,
        driver_errno: Optional[Any] = None,
        details: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Initialise, recording the logical operation and driver error number."""
        merged: Dict[str, Any] = dict(details) if details else {}
        if operation:
            merged.setdefault("operation", operation)
        if driver_errno is not None:
            merged.setdefault("driver_errno", driver_errno)
        super().__init__(message, details=merged, **kwargs)


class DatabaseUnavailableError(DatabaseError):
    """The database could not be reached, or the connection dropped."""

    status_code = 503
    error_code = "DATABASE_UNAVAILABLE"
    message = "The database is currently unavailable."


class QueryExecutionError(DatabaseError):
    """A statement was rejected or failed during execution."""

    error_code = "QUERY_EXECUTION_FAILED"
    message = "The database rejected the statement."


class IntegrityViolationError(DatabaseError):
    """A write violated a constraint - a conflict, not a server fault."""

    status_code = 409
    error_code = "INTEGRITY_VIOLATION"
    message = "The write violated a data integrity constraint."


class SerializationError(AppError):
    """Stored data could not be decoded into its domain representation.

    Distinct from :class:`ValidationError`: the bad data is ours, not the
    caller's, so this is a 500 rather than a 422.
    """

    status_code = 500
    error_code = "SERIALIZATION_ERROR"
    message = "Stored data could not be interpreted."


class ConfigurationError(AppError):
    """The application is misconfigured - missing credentials, absent setting."""

    status_code = 500
    error_code = "CONFIGURATION_ERROR"
    message = "The application is not configured correctly."


class ExternalServiceError(InfrastructureError):
    """A third-party API (identity provider, ticketing, notifications) failed."""

    error_code = "EXTERNAL_SERVICE_ERROR"
    message = "An external service call failed."

    def __init__(
        self,
        message: Optional[str] = None,
        *,
        service: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Initialise, naming the service that failed."""
        merged: Dict[str, Any] = dict(details) if details else {}
        if service:
            merged.setdefault("service", service)
        super().__init__(message, details=merged, **kwargs)


class OperationFailedError(AppError):
    """A multi-step domain operation failed without a more specific cause.

    The fallback for translating a failed ``Result`` at a boundary. Prefer a
    specific subclass wherever the cause is actually known.
    """

    status_code = 400
    error_code = "OPERATION_FAILED"
    message = "The operation could not be completed."


# ============================================================================
# BACKWARD-COMPATIBLE ALIASES
# ============================================================================
# The previous hierarchy was rooted at DomainException with NotFoundError.
# These aliases keep existing imports working; prefer the names above.

DomainException = AppError
NotFoundError = ResourceNotFoundError


__all__ = [
    "AppError",
    "ValidationError",
    "PolicyValidationError",
    "ResourceNotFoundError",
    "ConflictError",
    "AlreadyExistsError",
    "AuthenticationError",
    "AuthorizationError",
    "GovernanceViolationError",
    "InfrastructureError",
    "DatabaseError",
    "DatabaseUnavailableError",
    "QueryExecutionError",
    "IntegrityViolationError",
    "SerializationError",
    "ConfigurationError",
    "ExternalServiceError",
    "OperationFailedError",
    # Aliases
    "DomainException",
    "NotFoundError",
]

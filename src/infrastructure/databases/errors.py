"""Translate database driver exceptions into domain exceptions.

This module is the *only* place that knows what a Snowflake or Databricks
driver exception looks like. Repositories catch :data:`DRIVER_ERRORS` - a
concrete tuple, never bare ``Exception`` - and hand the exception here to be
re-raised as the matching :class:`~src.domain.core.exceptions.AppError`.

Keeping the mapping here means the domain layer never imports a driver, and a
new provider is one entry in :data:`_SNOWFLAKE_MAP` rather than a sweep through
every repository.

Driver imports are optional: a deployment that ships only one provider (or the
Streamlit-native app package, where connectors are resolved at runtime) still
imports this module cleanly, just with a smaller ``DRIVER_ERRORS`` tuple.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, NoReturn, Optional, Tuple, Type

from src.domain.core.exceptions import (
    AppError,
    AuthenticationError,
    AuthorizationError,
    DatabaseError,
    DatabaseUnavailableError,
    IntegrityViolationError,
    QueryExecutionError,
    SerializationError,
)

logger = logging.getLogger(__name__)


# ============================================================================
# OPTIONAL DRIVER IMPORTS
# ============================================================================

def _load_snowflake() -> Tuple[
    Tuple[Type[BaseException], ...],
    Dict[Type[BaseException], Type[AppError]],
]:
    """The Snowflake driver's error base and its domain mapping, if installed."""
    # Imported lazily and by name: the driver is an optional dependency, so a
    # module-level import would break deployments that ship another provider.
    try:  # pragma: no cover - depends on the installed provider
        from snowflake.connector import errors as sf  # pylint: disable=import-outside-toplevel
    except ImportError:  # pragma: no cover
        logger.debug("Snowflake connector not installed; driver translation reduced.")
        return (), {}

    return (sf.Error,), {
        # Unreachable / transport-level: retryable, the statement never ran.
        sf.InterfaceError: DatabaseUnavailableError,
        sf.OperationalError: DatabaseUnavailableError,
        sf.ServiceUnavailableError: DatabaseUnavailableError,
        sf.GatewayTimeoutError: DatabaseUnavailableError,
        sf.BadGatewayError: DatabaseUnavailableError,
        sf.RequestTimeoutError: DatabaseUnavailableError,
        sf.RequestExceedMaxRetryError: DatabaseUnavailableError,
        sf.InternalServerError: DatabaseUnavailableError,
        # The statement reached Snowflake and was rejected.
        sf.ProgrammingError: QueryExecutionError,
        sf.NotSupportedError: QueryExecutionError,
        sf.DataError: QueryExecutionError,
        sf.InternalError: DatabaseError,
        sf.IntegrityError: IntegrityViolationError,
        # Session-level credential problems.
        sf.TokenExpiredError: AuthenticationError,
        sf.RefreshTokenError: AuthenticationError,
        sf.ForbiddenError: AuthorizationError,
    }


_SNOWFLAKE_BASE, _SNOWFLAKE_MAP = _load_snowflake()

# Adding a provider: give it a ``_load_<provider>()`` returning its driver's
# error base plus a type -> domain-exception mapping, then extend
# ``DRIVER_ERRORS`` and ``_DRIVER_MAP`` below. The Databricks client currently
# executes through the shared base client and raises no driver-specific types,
# so it needs no entry.
_DRIVER_MAP: Dict[Type[BaseException], Type[AppError]] = dict(_SNOWFLAKE_MAP)


# Snowflake error numbers that mean "you are not allowed", not "we broke".
# ProgrammingError is the driver's catch-all for server-side rejections, so the
# errno is the only way to tell a privilege problem from a syntax problem.
_PRIVILEGE_ERRNOS = frozenset({3001, 3003, 3005, 3011, 3041, 90105})
_AUTH_ERRNOS = frozenset({250001, 251005, 251006, 390100, 390101, 390114, 390195})


# ============================================================================
# PUBLIC CATCH TUPLE
# ============================================================================

#: The tuple repositories should catch instead of ``Exception``. Includes the
#: stdlib errors a cursor/serialisation path can legitimately raise.
DRIVER_ERRORS: Tuple[Type[BaseException], ...] = _SNOWFLAKE_BASE + (
    OSError,              # socket/TLS failures surfacing under the driver
    json.JSONDecodeError,
    UnicodeDecodeError,
    KeyError,             # a column absent from a SHOW/SELECT result row
    TypeError,            # a NULL where a value was structurally required
    ValueError,           # unparseable timestamp/number from a result set
)


# ============================================================================
# TRANSLATION
# ============================================================================

def _errno_of(err: BaseException) -> Optional[Any]:
    """The driver's numeric error code, when it exposes one."""
    return getattr(err, "errno", None)


def _classify(err: BaseException) -> Type[AppError]:
    """The domain exception class that best describes ``err``."""
    errno = _errno_of(err)
    if errno is not None:
        if errno in _PRIVILEGE_ERRNOS:
            return AuthorizationError
        if errno in _AUTH_ERRNOS:
            return AuthenticationError

    # Walk the MRO so an unmapped driver subclass still lands on its parent's
    # classification rather than the generic fallback. __mro__[0] is the exact
    # type, so this covers the exact-match case too.
    for base in type(err).__mro__:
        mapped = _DRIVER_MAP.get(base)
        if mapped is not None:
            return mapped

    # Stdlib fallbacks: a malformed stored payload is our data being wrong,
    # which is a 500, not a caller-fixable 4xx.
    if isinstance(err, (json.JSONDecodeError, UnicodeDecodeError, KeyError, TypeError, ValueError)):
        return SerializationError
    if isinstance(err, OSError):
        return DatabaseUnavailableError
    return DatabaseError


def translate_driver_error(
    err: BaseException,
    operation: str,
    *,
    details: Optional[Dict[str, Any]] = None,
) -> AppError:
    """The domain exception describing ``err``, ready to ``raise ... from err``.

    ``operation`` is the logical action being attempted ("list native users",
    "provision user"), used in the message and recorded in ``details``. The
    driver's own text is deliberately kept out of ``message`` - it can carry
    query fragments - and the full exception is logged instead.
    """
    error_cls = _classify(err)
    errno = _errno_of(err)
    payload: Dict[str, Any] = {"operation": operation}
    if details:
        payload.update(details)
    if errno is not None:
        payload["driver_errno"] = errno

    logger.error(
        "Database failure during %s: %s: %s",
        operation, type(err).__name__, err, exc_info=err,
    )

    message = f"Failed to {operation}."
    if issubclass(error_cls, AuthorizationError):
        message = f"Insufficient database privileges to {operation}."
    elif issubclass(error_cls, AuthenticationError):
        message = "The database session is no longer authenticated."
    elif issubclass(error_cls, SerializationError):
        message = f"Stored data could not be interpreted while attempting to {operation}."
    elif issubclass(error_cls, DatabaseUnavailableError):
        message = f"The database was unreachable while attempting to {operation}."

    return error_cls(message, details=payload)


def raise_translated(
    err: BaseException,
    operation: str,
    *,
    details: Optional[Dict[str, Any]] = None,
) -> NoReturn:
    """Raise the translated error, chaining ``err`` to preserve the traceback."""
    raise translate_driver_error(err, operation, details=details) from err


# Substrings in a driver's error text, matched in order, that pin down the
# cause well enough to classify it. Only reached when the client returned the
# error as a string instead of raising - see raise_for_execute_error.
_EXECUTE_ERROR_SIGNATURES: Tuple[Tuple[Tuple[str, ...], Type[AppError], str], ...] = (
    (
        ("insufficient privileges", "not authorized", "access denied"),
        AuthorizationError,
        "Insufficient database privileges to {operation}.",
    ),
    (
        ("authentication token", "session expired", "expired token"),
        AuthenticationError,
        "The database session is no longer authenticated.",
    ),
    (
        ("already exists", "duplicate"),
        IntegrityViolationError,
        "Failed to {operation}.",
    ),
    (
        ("could not connect", "connection", "timed out", "timeout"),
        DatabaseUnavailableError,
        "The database was unreachable while attempting to {operation}.",
    ),
)


def raise_for_execute_error(
    error: str,
    operation: str,
    *,
    details: Optional[Dict[str, Any]] = None,
) -> NoReturn:
    """Raise for the string error returned by ``DatabaseClientProtocol.execute``.

    The clients return ``(cursor, error_message)`` rather than raising, so this
    is the equivalent boundary for that calling convention. There is no
    exception to chain, but the driver text is still kept out of the message.
    """
    payload: Dict[str, Any] = {"operation": operation}
    if details:
        payload.update(details)

    lowered = (error or "").lower()
    logger.error("Database failure during %s: %s", operation, error)

    for tokens, error_cls, template in _EXECUTE_ERROR_SIGNATURES:
        if any(token in lowered for token in tokens):
            raise error_cls(template.format(operation=operation), details=payload)
    raise QueryExecutionError(f"Failed to {operation}.", details=payload)


__all__ = [
    "DRIVER_ERRORS",
    "translate_driver_error",
    "raise_translated",
    "raise_for_execute_error",
]

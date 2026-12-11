"""Bridge domain ``Result`` values into the exception boundary.

Domain services report expected, business-rule failures by returning a failed
``Result`` rather than raising. Endpoints need either the value or an error
response. These helpers do that translation in one place, raising the
:class:`~src.domain.core.exceptions.AppError` subclass that matches the
failure so ``src.api.error_handlers`` renders it in the standard envelope.

Unexpected failures never reach here: repositories translate driver exceptions
into ``AppError`` at the infrastructure boundary, and those propagate straight
past the domain to the handler with their own status code intact.
"""

from __future__ import annotations

from typing import Any, NoReturn, TypeVar, overload

from src.domain.core.contracts import Result
from src.domain.core.exceptions import (
    AppError,
    OperationFailedError,
    ResourceNotFoundError,
    SerializationError,
    ValidationError,
)

T = TypeVar("T")


def _raise_failure(result: Result, error_cls: type[AppError]) -> NoReturn:
    """Raise ``error_cls`` describing a failed ``Result``.

    The individual error strings go into ``details.errors`` so clients can show
    them separately, rather than being flattened into one message.
    """
    errors = list(result.errors or [])
    message = errors[0] if errors else "The operation could not be completed."
    if issubclass(error_cls, ValidationError):
        raise error_cls(message, errors=errors)
    raise error_cls(message, details={"errors": errors} if len(errors) > 1 else None)


@overload
def unwrap(result: Result[T | None]) -> T: ...
@overload
def unwrap(result: Result[T]) -> T: ...


def unwrap(result: Result[Any]) -> Any:
    """The result's value, or a 400 describing why the operation failed.

    Overloaded for the same reason as :func:`require` - both forms yield a
    non-optional value, because a ``None`` payload raises here.
    """
    if not result.success:
        _raise_failure(result, OperationFailedError)
    if result.value is None:
        raise SerializationError("The operation returned no value.")
    return result.value


@overload
def unwrap_optional(result: Result[T | None]) -> T | None: ...
@overload
def unwrap_optional(result: Result[T]) -> T | None: ...


def unwrap_optional(result: Result[Any]) -> Any:
    """The result's value, allowing ``None`` as a legitimate answer."""
    if not result.success:
        _raise_failure(result, OperationFailedError)
    return result.value


@overload
def unwrap_validated(result: Result[T | None]) -> T: ...
@overload
def unwrap_validated(result: Result[T]) -> T: ...


def unwrap_validated(result: Result[Any]) -> Any:
    """The result's value, reporting failure as a 422 rather than a 400.

    Use where the failed ``Result`` carries validation messages meant for a
    form or policy editor, so the client can bind them to fields.
    """
    if not result.success:
        _raise_failure(result, ValidationError)
    if result.value is None:
        raise SerializationError("The operation returned no value.")
    return result.value


@overload
def require(result: Result[T | None], not_found_detail: str) -> T: ...
@overload
def require(result: Result[T], not_found_detail: str) -> T: ...


def require(result: Result[Any], not_found_detail: str) -> Any:
    """The result's value, treating ``None`` as a 404.

    Overloaded because ``Result``'s type parameter is invariant, so a single
    signature cannot accept both ``Result[X]`` and ``Result[Optional[X]]``.
    Both forms return a non-optional ``X``: this function's contract is that it
    raises rather than returning ``None``, and the overloads let callers see
    that instead of having to re-check a value that can no longer be ``None``.
    """
    if not result.success:
        _raise_failure(result, OperationFailedError)
    value = result.value
    if value is None:
        raise ResourceNotFoundError(message=not_found_detail)
    return value


__all__ = ["unwrap", "unwrap_optional", "unwrap_validated", "require"]

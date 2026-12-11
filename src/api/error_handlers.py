"""The application's single HTTP error boundary.

Every error response the API emits is rendered here, in one shape:

    {"error": {"code": "...", "message": "...", "details": {}}}

Endpoints therefore contain no ``try``/``except``. They raise (or let a
repository raise) an :class:`~src.domain.core.exceptions.AppError`, and the
handlers below turn it into that envelope with the status code the exception
already carries.

Three classes of error arrive here:

* ``AppError`` - deliberate, already classified. Rendered as-is and logged at
  WARNING for 4xx, ERROR for 5xx.
* ``HTTPException`` / ``RequestValidationError`` - raised by FastAPI itself
  (unknown route, unparseable body, dependency failure). Normalised into the
  same envelope so clients never have to handle two error shapes.
* Anything else - a bug. Logged with a full traceback and reported as an opaque
  500; the exception text is never returned, since it can carry SQL fragments,
  identifiers, or credentials.

Ordering note: the catch-all lives in :func:`catch_unhandled_errors`, an HTTP
middleware, rather than only in an ``Exception`` handler. Starlette's
``ServerErrorMiddleware`` sits *outside* ``CORSMiddleware``, so a response
produced there carries no CORS headers and the browser shows the SPA an opaque
network failure instead of the 500 body. Catching inside the middleware stack
keeps CORS applied. The ``Exception`` handler is still registered as a backstop
for anything raised outside that middleware.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar, cast

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ExceptionHandler

from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


# Status codes mapped to the error_code a bare HTTPException should report, so
# framework-raised errors read the same as domain-raised ones.
_STATUS_ERROR_CODES: dict[int, str] = {
    400: "BAD_REQUEST",
    401: "AUTHENTICATION_FAILED",
    403: "NOT_AUTHORIZED",
    404: "RESOURCE_NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    500: "INTERNAL_SERVER_ERROR",
    502: "INFRASTRUCTURE_ERROR",
    503: "SERVICE_UNAVAILABLE",
    504: "UPSTREAM_TIMEOUT",
}

_UNEXPECTED_MESSAGE = "An unexpected error occurred. The incident has been logged."


# ============================================================================
# ENVELOPE
# ============================================================================

def error_response(
    status_code: int,
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> JSONResponse:
    """A JSON response in the standard error envelope."""
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
            }
        },
    )


def _log_app_error(request: Request, exc: AppError) -> None:
    """Log an ``AppError`` at a severity matching its status code."""
    context = "%s %s -> %s %s: %s"
    args = (
        request.method,
        request.url.path,
        exc.status_code,
        exc.error_code,
        exc.message,
    )
    if exc.status_code >= 500:
        # 5xx means our problem, so keep the chained cause from the raise site.
        logger.error(context, *args, exc_info=exc)
    else:
        logger.warning(context, *args)


# ============================================================================
# HANDLERS
# ============================================================================

async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    """Render a deliberate application error."""
    _log_app_error(request, exc)
    return error_response(exc.status_code, exc.error_code, exc.message, exc.details)


async def handle_http_exception(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Normalise a framework ``HTTPException`` into the standard envelope."""
    code = _STATUS_ERROR_CODES.get(exc.status_code, "HTTP_ERROR")

    # Starlette declares detail as `str | None`, but FastAPI accepts any
    # JSON-serialisable value and callers in this codebase pass dicts. The
    # annotation widens it back to what actually arrives; without it a type
    # checker narrows the dict branch below to Never.
    detail: Any = exc.detail

    # A string is the message; a dict is structured context that belongs in
    # details rather than being stringified.
    if isinstance(detail, str):
        message, details = detail, {}
    elif isinstance(detail, dict):
        message = str(detail.get("message") or code)
        details = {k: v for k, v in detail.items() if k != "message"}
    else:
        message, details = str(detail), {}

    logger.warning(
        "%s %s -> %s %s: %s",
        request.method, request.url.path, exc.status_code, code, message,
    )
    response = error_response(exc.status_code, code, message, details)
    # Preserve auth challenges and Allow headers, which clients depend on.
    for header, value in (getattr(exc, "headers", None) or {}).items():
        response.headers[header] = value
    return response


async def handle_request_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Render a request-body/query validation failure as a 422."""
    field_errors = [
        {
            "field": ".".join(str(part) for part in err.get("loc", ()) if part != "body"),
            "message": err.get("msg", "Invalid value."),
            "type": err.get("type", "value_error"),
        }
        for err in exc.errors()
    ]
    logger.warning(
        "%s %s -> 422 VALIDATION_ERROR: %d field error(s)",
        request.method, request.url.path, len(field_errors),
    )
    return error_response(
        422,
        "VALIDATION_ERROR",
        "The request failed validation.",
        {"errors": field_errors},
    )


async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    """Render an unclassified exception as an opaque 500."""
    logger.exception(
        "Unhandled %s on %s %s",
        type(exc).__name__, request.method, request.url.path, exc_info=exc,
    )
    return error_response(500, "INTERNAL_SERVER_ERROR", _UNEXPECTED_MESSAGE)


# ============================================================================
# MIDDLEWARE CATCH-ALL
# ============================================================================

async def catch_unhandled_errors(request: Request, call_next) -> Response:
    """Convert any escaping exception into the standard envelope, inside CORS.

    Registered before ``CORSMiddleware`` in the app factory so that CORS wraps
    it and error responses stay readable to the browser SPA.
    """
    try:
        return await call_next(request)
    except AppError as exc:
        # Normally handled by ExceptionMiddleware; caught here too because an
        # AppError raised by an outer middleware would otherwise bypass it.
        return await handle_app_error(request, exc)
    except StarletteHTTPException as exc:
        return await handle_http_exception(request, exc)
    # The one deliberate broad catch in the codebase: this is the outermost
    # boundary, and its whole job is to ensure no exception type escapes as an
    # unshaped response. It logs the full traceback and leaks nothing.
    except Exception as exc:  # pylint: disable=broad-except
        return await handle_unexpected_error(request, exc)


# ============================================================================
# REGISTRATION
# ============================================================================

_E = TypeVar("_E", bound=Exception)


def _register(
    app: FastAPI,
    exc_class: type[_E],
    handler: Callable[[Request, _E], Awaitable[JSONResponse]],
) -> None:
    """Register ``handler`` for ``exc_class`` with its exception parameter typed precisely.

    Starlette declares every handler as taking a bare ``Exception`` even though it only
    ever calls a handler with an instance of the class it was registered for, so a
    handler written against the specific subclass is rejected by the type checker.
    The cast below is the one place that known gap is bridged.
    """
    app.add_exception_handler(exc_class, cast(ExceptionHandler, handler))


def register_exception_handlers(app: FastAPI) -> None:
    """Wire every error boundary onto ``app``.

    Call from the app factory before adding ``CORSMiddleware``, so the
    catch-all middleware ends up inside the CORS layer.
    """
    app.middleware("http")(catch_unhandled_errors)

    _register(app, AppError, handle_app_error)
    _register(app, StarletteHTTPException, handle_http_exception)
    _register(app, RequestValidationError, handle_request_validation_error)
    # Backstop for exceptions raised outside the middleware chain.
    _register(app, Exception, handle_unexpected_error)


__all__ = [
    "error_response",
    "register_exception_handlers",
    "catch_unhandled_errors",
    "handle_app_error",
    "handle_http_exception",
    "handle_request_validation_error",
    "handle_unexpected_error",
]

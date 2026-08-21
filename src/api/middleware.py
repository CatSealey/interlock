"""Cross-cutting HTTP middleware for the API."""

from __future__ import annotations

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint

from src.infrastructure.databases.provider_auth import begin_request


async def surface_expired_session(request: Request, call_next: RequestResponseEndpoint) -> Response:
    """Answer 401 when a response was produced over a dead provider session.

    Read paths degrade a failed query to an empty result, which would render an
    expired Snowflake session as "no roles / no service accounts / no drift" — a
    wrong answer, and a dangerous one in a security tool. The provider client
    records session-level failures as it sees them; if any occurred while
    producing an otherwise-successful response, the caller is told to
    re-authenticate rather than left trusting empty data. Ordinary per-query
    failures still degrade quietly, as before.
    """
    recorder = begin_request()
    response = await call_next(request)

    if recorder.expired and response.status_code < 400:
        return JSONResponse(
            status_code=401,
            content={
                "detail": "Snowflake session expired — please authenticate again.",
                "provider_error": recorder.message,
            },
        )
    return response


async def add_cache_headers(request: Request, call_next: RequestResponseEndpoint) -> Response:
    """Let clients reuse GET responses briefly, to cut refetching."""
    response = await call_next(request)
    if request.method == "GET" and response.status_code == 200:
        if not response.headers.get("Cache-Control"):
            response.headers["Cache-Control"] = "public, max-age=60"
    return response

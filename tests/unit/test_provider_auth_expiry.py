"""An expired provider session must surface as 401, not an empty 200."""

import asyncio

from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from starlette.requests import Request

from src.api.middleware import surface_expired_session
from src.infrastructure.databases.provider_auth import (
    begin_request,
    is_auth_expired,
    record_if_auth_expired,
)

EXPIRED = "390114 (08001): Authentication token has expired.  The user must authenticate again."
MISSING_TABLE = "002003 (42S02): Table 'FOO' does not exist"


class TestIsAuthExpired:
    def test_recognises_expired_token_error(self):
        assert is_auth_expired(EXPIRED)

    def test_recognises_session_gone(self):
        assert is_auth_expired("390112 (08001): Session no longer exists.")

    def test_ignores_ordinary_query_failure(self):
        assert not is_auth_expired(MISSING_TABLE)

    def test_ignores_connectivity_failure_sharing_the_sqlstate(self):
        # 08001 alone is not evidence of an expired credential.
        assert not is_auth_expired("250001 (08001): Could not connect to Snowflake")

    def test_ignores_absent_error(self):
        assert not is_auth_expired(None)
        assert not is_auth_expired("")


class TestRecorder:
    def test_records_only_session_failures(self):
        recorder = begin_request()
        record_if_auth_expired(MISSING_TABLE)
        assert not recorder.expired

        record_if_auth_expired(EXPIRED)
        assert recorder.expired
        assert recorder.message == EXPIRED

    def test_keeps_the_first_failure(self):
        recorder = begin_request()
        record_if_auth_expired(EXPIRED)
        record_if_auth_expired("390111 (08001): Authentication token has expired.")
        assert recorder.message == EXPIRED

    def test_no_recorder_outside_a_request_is_harmless(self):
        # Streamlit drives the same client with no request in flight.
        record_if_auth_expired(EXPIRED)  # must not raise


def _handle(provider_error, status_code=200):
    """Run the middleware over a handler that hit `provider_error` and degraded."""

    async def call_next(_request):
        # A sync endpoint runs in a worker thread with a *copy* of the request
        # context, so going through the threadpool pins down that the shared
        # recorder is still reachable from there.
        await run_in_threadpool(record_if_auth_expired, provider_error)
        return JSONResponse(status_code=status_code, content=[])

    request = Request({"type": "http", "method": "GET", "path": "/", "headers": []})
    return asyncio.run(surface_expired_session(request, call_next))


class TestMiddleware:
    def test_expiry_becomes_401(self):
        response = _handle(EXPIRED)
        assert response.status_code == 401
        assert EXPIRED.encode() in response.body

    def test_ordinary_query_failure_still_degrades_quietly(self):
        assert _handle(MISSING_TABLE).status_code == 200

    def test_clean_response_is_untouched(self):
        assert _handle(None).status_code == 200

    def test_existing_error_response_is_preserved(self):
        # A handler that already failed keeps its own status.
        assert _handle(EXPIRED, status_code=500).status_code == 500

    def test_recorder_does_not_leak_between_requests(self):
        assert _handle(EXPIRED).status_code == 401
        assert _handle(MISSING_TABLE).status_code == 200

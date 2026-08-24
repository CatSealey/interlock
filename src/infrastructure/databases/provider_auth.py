"""Session-level authentication failures, kept distinct from data failures.

Read paths across this codebase deliberately degrade a failed query to an empty
result, so a caller cannot tell "no rows" from "your session died". For ordinary
query failures that is the right trade; for an expired session it renders as
"this account has no roles / no service accounts / no drift", which is a wrong
answer rather than an error.

A provider client records session-level failures against a request-scoped
recorder while still returning its usual ``(cursor, error)`` tuple, so every
existing degrade-to-empty path keeps working. The API layer inspects the
recorder once the handler has run and answers 401 instead of a misleading 200.
"""

from __future__ import annotations

import re
from contextvars import ContextVar
from typing import Optional

# Snowflake error codes that mean the session itself is no longer usable:
# expired token, expired master token, session gone, session dropped.
_SESSION_ERROR_CODES = ("390114", "390111", "390112", "390195")

_SESSION_ERROR_PHRASES = (
    "authentication token has expired",
    "session token has expired",
    "session no longer exists",
    "session does not exist",
    "must authenticate again",
)

_CODE_PATTERN = re.compile(r"\b(" + "|".join(_SESSION_ERROR_CODES) + r")\b")


def is_auth_expired(error: Optional[str]) -> bool:
    """Whether an error message describes an unusable session rather than a bad query.

    Matches explicit session error codes and their wording. A bare ``08001``
    sqlstate is not enough: it also covers "could not reach the account", which
    is an availability problem, not an expired credential.
    """
    if not error:
        return False
    text = str(error)
    return bool(_CODE_PATTERN.search(text)) or any(
        phrase in text.lower() for phrase in _SESSION_ERROR_PHRASES
    )


class AuthExpiryRecorder:
    """Collects session-level failures seen while handling one request."""

    def __init__(self) -> None:
        """Initialize the component."""
        self.message: Optional[str] = None

    @property
    def expired(self) -> bool:
        """Execute the expired operation."""
        return self.message is not None

    def record(self, error: str) -> None:
        """Remember the first session failure; later ones add nothing."""
        if self.message is None:
            self.message = error


# A mutable recorder is stored rather than a flag: sync endpoints run in a
# worker thread with a *copy* of the request context, so a `set()` there would
# be invisible to the middleware, while mutations to a shared object are not.
_RECORDER: ContextVar[Optional[AuthExpiryRecorder]] = ContextVar(
    "provider_auth_recorder", default=None
)


def begin_request() -> AuthExpiryRecorder:
    """Install a fresh recorder for the current request and return it."""
    recorder = AuthExpiryRecorder()
    _RECORDER.set(recorder)
    return recorder


def current_recorder() -> Optional[AuthExpiryRecorder]:
    """The recorder for the current request, or None outside one (e.g. Streamlit)."""
    return _RECORDER.get()


def record_if_auth_expired(error: Optional[str]) -> None:
    """Note a session-level failure, if that is what this error is.

    Safe to call from anywhere: outside a request there is no recorder and this
    does nothing.
    """
    if not is_auth_expired(error):
        return
    recorder = _RECORDER.get()
    if recorder is not None:
        recorder.record(str(error))

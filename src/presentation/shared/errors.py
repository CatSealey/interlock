"""The Streamlit error boundary.

The FastAPI app has one central place that turns an
:class:`~src.domain.core.exceptions.AppError` into a response
(``src.api.error_handlers``). The Streamlit pages need the same thing, because
they call the same domain services and therefore see the same typed errors -
without it, every view re-invents `except Exception: st.error(str(e))`, which
both swallows real bugs and shows the operator a raw driver string.

Two entry points:

* :func:`render_app_error` - draw one error, using the type to decide the
  severity and what the operator can do about it. A blocked guardrail is not
  an outage and must not look like one.
* :func:`boundary` - a context manager wrapping a block of view code. Typed
  errors are rendered; anything else is re-raised, because an unexpected
  exception in a view is a bug and should reach Streamlit's own handler with
  its traceback rather than being painted as a tidy red box.
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Iterator, Optional

import streamlit as st

from src.domain.core.exceptions import (
    AppError,
    AuthenticationError,
    AuthorizationError,
    ConfigurationError,
    DatabaseUnavailableError,
    GovernanceViolationError,
    ResourceNotFoundError,
    ValidationError,
)

logger = logging.getLogger(__name__)


def _remediation_for(exc: AppError) -> Optional[str]:
    """The most useful next step we can offer for this error, if any."""
    explicit = exc.details.get("remediation")
    if explicit:
        return str(explicit)
    if isinstance(exc, AuthenticationError):
        return "Re-authenticate to the provider, then retry."
    if isinstance(exc, AuthorizationError):
        return (
            "This action needs a role with higher privileges - "
            "usually SECURITYADMIN or ACCOUNTADMIN."
        )
    if isinstance(exc, DatabaseUnavailableError):
        return "The provider is unreachable. Check the connection, then retry."
    if isinstance(exc, ConfigurationError):
        return "Complete the setup steps in Settings, then retry."
    return None


def render_app_error(exc: AppError, *, context: str = "") -> None:
    """Render one typed error, choosing severity from its meaning.

    ``context`` names the operation being attempted, e.g. "load templates".
    """
    prefix = f"Could not {context}: " if context else ""

    # A guardrail refusal is the product working as designed, so it is a
    # warning with a route forward - not a red failure.
    if isinstance(exc, GovernanceViolationError):
        st.warning(f"🔒 {prefix}{exc.message}")
    elif isinstance(exc, ResourceNotFoundError):
        st.info(f"{prefix}{exc.message}")
    elif isinstance(exc, ValidationError):
        st.warning(f"{prefix}{exc.message}")
        for item in exc.details.get("errors", []) or []:
            st.caption(f"• {item}")
    else:
        st.error(f"{prefix}{exc.message}")

    remediation = _remediation_for(exc)
    if remediation:
        st.caption(remediation)

    # 5xx-equivalents are our fault and worth a traceback in the log; the
    # operator still only sees the sanitised message above.
    if exc.status_code >= 500:
        logger.error(
            "Presentation error during %s: %s",
            context or "view render", exc.error_code, exc_info=exc,
        )
    else:
        logger.info(
            "Presentation error during %s: %s: %s",
            context or "view render", exc.error_code, exc.message,
        )


@contextmanager
def boundary(context: str = "", *, rerun_safe: bool = True) -> Iterator[None]:
    """Render any ``AppError`` raised inside the block.

    Anything that is not an ``AppError`` propagates: an unexpected exception in
    a view is a defect, and hiding it behind a red box is how "the page looks
    fine but the data is wrong" bugs survive.

    ``rerun_safe`` exists because Streamlit signals control flow with
    exceptions (``st.rerun`` / ``st.stop``); those inherit from
    ``BaseException`` in current versions and so pass through untouched either
    way, but the flag documents the intent at call sites that stop the script.
    """
    del rerun_safe  # documentation only; see docstring
    try:
        yield
    except AppError as exc:
        render_app_error(exc, context=context)


__all__ = ["boundary", "render_app_error"]

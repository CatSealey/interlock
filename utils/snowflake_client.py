from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SessionContext:
    available: bool
    session: Any | None
    message: str


class SessionContextProvider(ABC):
    @abstractmethod
    def get_session_context(self) -> SessionContext:
        raise NotImplementedError


class SnowparkSessionProvider(SessionContextProvider):
    def get_session_context(self) -> SessionContext:
        try:
            from snowflake.snowpark.context import get_active_session
        except Exception:
            return SessionContext(
                available=False,
                session=None,
                message=(
                    'Snowpark is not available in the current environment. '
                    'The app is running in prototype mode without a live Snowflake session.'
                ),
            )

        try:
            session = get_active_session()
        except Exception:
            return SessionContext(
                available=False,
                session=None,
                message=(
                    'No active Snowpark session was detected. '
                    'Run inside Snowflake or add local connection wiring in a later slice.'
                ),
            )

        return SessionContext(
            available=True,
            session=session,
            message='Connected to Snowflake.',
        )


class StaticSessionProvider(SessionContextProvider):
    def __init__(self, session_context: SessionContext) -> None:
        self._session_context = session_context

    def get_session_context(self) -> SessionContext:
        return self._session_context


def get_session_context(provider: SessionContextProvider | None = None) -> SessionContext:
    active_provider = provider or SnowparkSessionProvider()
    return active_provider.get_session_context()

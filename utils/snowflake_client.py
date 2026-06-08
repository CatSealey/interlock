from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, List, Dict

try:
    import pandas as pd
except ImportError:
    pd = None


@dataclass(frozen=True)
class SessionContext:
    available: bool
    session: Any | None
    message: str


class SessionContextProvider(ABC):
    @abstractmethod
    def get_session_context(self) -> SessionContext:
        raise NotImplementedError


class MockSnowflakeSession:
    def __init__(self):
        self.executed_queries = []

    def sql(self, query: str):
        self.executed_queries.append(query)
        return MockResult(query)

    def close(self):
        pass


class MockResult:
    def __init__(self, query: str):
        self.query = query.upper()
        self._data = self._get_mock_data()

    def _get_mock_data(self) -> List[Dict[str, Any]]:
        if 'RBAC_ROLE_DEFINITIONS' in self.query:
            return [
                {'ROLE_NAME': 'DATA__ENGINEER__ACCOUNT', 'OWNER': 'admin', 'ACTIVE': True},
                {'ROLE_NAME': 'DATA__ANALYST__ACCOUNT', 'OWNER': 'admin', 'ACTIVE': True},
                {'ROLE_NAME': 'READER__ACCOUNT', 'OWNER': 'admin', 'ACTIVE': True},
            ]
        if 'RLS_POLICY_DEFINITIONS' in self.query:
            return [
                {'POLICY_NAME': 'RAP_DEPT', 'TABLE_NAME': 'EMPLOYEES', 'STATUS': 'ACTIVE'},
                {'POLICY_NAME': 'RAP_REGION', 'TABLE_NAME': 'SALES', 'STATUS': 'ACTIVE'},
            ]
        if 'SOD_CONFLICT_RULES' in self.query:
            return [
                {'ROLE1': 'APPROVER', 'ROLE2': 'REQUESTOR', 'CONFLICT_LEVEL': 'CRITICAL'},
                {'ROLE1': 'TRADER', 'ROLE2': 'RISK_MANAGER', 'CONFLICT_LEVEL': 'HIGH'},
            ]
        if 'RBAC_ROLE_BINDINGS' in self.query:
            return [
                {'USER_NAME': 'john.doe@company.com', 'ROLE_NAME': 'DATA__ENGINEER__ACCOUNT'},
                {'USER_NAME': 'jane.smith@company.com', 'ROLE_NAME': 'DATA__ANALYST__ACCOUNT'},
            ]
        if 'GOVERNANCE_AUDIT_LOG' in self.query:
            return [
                {'ACTION': 'GRANT_ROLE', 'USER': 'admin', 'TIMESTAMP': '2026-01-15 10:00:00'},
                {'ACTION': 'CREATE_POLICY', 'USER': 'admin', 'TIMESTAMP': '2026-01-15 10:15:00'},
            ]
        return []

    def collect(self) -> List[Dict[str, Any]]:
        return self._data

    def to_pandas(self):
        if pd is None:
            raise ImportError('pandas is required for to_pandas()')
        return pd.DataFrame(self._data)


class SnowparkSessionProvider(SessionContextProvider):
    def get_session_context(self) -> SessionContext:
        if os.getenv('MOCK_SNOWFLAKE') == 'true':
            return SessionContext(
                available=True,
                session=MockSnowflakeSession(),
                message='Running in mock mode with simulated data.',
            )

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

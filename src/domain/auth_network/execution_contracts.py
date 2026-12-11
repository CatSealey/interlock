"""Execution-gateway contracts for Auth/Network Security.

Kept separate from ``contracts.py`` so the domain layer defines execution
capability boundaries independently of persistence-oriented DTOs/repositories,
mirroring the RBAC domain's separation of ``RBACExecutionGateway`` from
``RoleRepository``.
"""

from typing import Any, Dict, List, Optional, Protocol


class AuthNetworkExecutionGateway(Protocol):
    """Contract for executing auth/network security changes against a provider."""

    provider: str
    session: Optional[Any]

    # -- authentication policy DDL --------------------------------------

    def create_authentication_policy(self, ddl: str) -> bool:
        """Execute a CREATE AUTHENTICATION POLICY statement"""
        ...

    def attach_authentication_policy(self, ddl: str) -> bool:
        """Execute an ALTER USER/ACCOUNT ... SET AUTHENTICATION POLICY statement"""
        ...

    # -- network policy DDL ----------------------------------------------

    def create_network_policy(self, ddl: str) -> bool:
        """Execute a CREATE NETWORK POLICY statement"""
        ...

    def attach_network_policy(self, ddl: str) -> bool:
        """Execute an ALTER USER/ACCOUNT ... SET NETWORK_POLICY statement"""
        ...

    def drop_network_policy(self, ddl: str) -> bool:
        """Execute a DROP NETWORK POLICY statement"""
        ...

    # -- session control ---------------------------------------------------

    def abort_session(self, ddl: str) -> bool:
        """Execute a SYSTEM$ABORT_SESSION statement"""
        ...

    # -- key-pair rotation ---------------------------------------------------

    def rotate_key_pair(self, ddl: str) -> bool:
        """Execute an ALTER USER ... SET RSA_PUBLIC_KEY[_2] statement"""
        ...

    # -- read-heavy discovery queries -------------------------------------

    def list_users(self) -> List[Dict[str, Any]]:
        """SHOW USERS - identity roster and service principal source data"""
        ...

    def list_network_policies(self) -> List[Dict[str, Any]]:
        """SHOW NETWORK POLICIES"""
        ...

    def list_authentication_policies(self) -> List[Dict[str, Any]]:
        """SHOW AUTHENTICATION POLICIES"""
        ...

    def get_login_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY for the given lookback window"""
        ...

    def get_active_sessions(self) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.SESSIONS currently active"""
        ...

    def get_query_history_ddl(self, hours: int = 24) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY filtered to DDL for audit trail"""
        ...


class LoginHistoryDiscoveryGateway(Protocol):
    """Narrower read-only contract for login-history telemetry.

    ``AuthNetworkExecutionGateway`` also satisfies this Protocol
    structurally, but ``LoginHistoryService`` only ever reads login
    history -- it never issues policy/session mutation calls -- so
    depending on this smaller interface (Interface Segregation) keeps its
    test doubles minimal.
    """

    def get_login_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY for the given lookback window"""
        ...

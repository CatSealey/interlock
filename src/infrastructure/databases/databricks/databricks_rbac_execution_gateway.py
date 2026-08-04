"""Databricks RBAC gateway.

Databricks/Unity Catalog governs access with catalog and schema grants to
groups, not with Snowflake-style account and database roles. That mapping has
not been designed, so mutating operations raise rather than reporting success
they did not achieve.

Reads return empty collections so status and diagnostic screens degrade to
"nothing found" instead of crashing.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.domain.rbac.contracts import DatabaseRoleGateway, RBACExecutionGateway

UNSUPPORTED = (
    "Databricks RBAC is not implemented. Unity Catalog uses catalog/schema "
    "grants to groups rather than Snowflake-style roles, and that mapping has "
    "not been designed yet."
)


class DatabricksRBACExecutionGateway(RBACExecutionGateway, DatabaseRoleGateway):
    """Databricks RBAC gateway: reads degrade, writes refuse."""

    provider = "databricks"

    def __init__(self, session: Optional[Any] = None, role_repo: Optional[Any] = None) -> None:
        self.session = session
        self.role_repo = role_repo

    # -- mutations: refuse rather than claim success --------------------

    def create_account_role(self, role_name: str, comment: str = "") -> bool:
        raise NotImplementedError(UNSUPPORTED)

    def create_database_role(self, database_name: str, role_name: str, comment: str = "") -> bool:
        raise NotImplementedError(UNSUPPORTED)

    def grant_role_to_user(self, role_name: str, user_name: str) -> bool:
        raise NotImplementedError(UNSUPPORTED)

    def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
        raise NotImplementedError(UNSUPPORTED)

    def revoke_role_from_user(self, role_name: str, user_name: str) -> bool:
        raise NotImplementedError(UNSUPPORTED)

    def revoke_role_from_role(self, parent_role: str, child_role: str) -> bool:
        raise NotImplementedError(UNSUPPORTED)

    def delete_role(self, role_name: str) -> bool:
        raise NotImplementedError(UNSUPPORTED)

    # -- reads: degrade to empty ---------------------------------------

    def get_provider_roles(self) -> List[str]:
        return []

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        return {}

    def list_databases(self) -> List[str]:
        return []

    def database_exists(self, database_name: str) -> bool:
        return False

    def list_database_roles(self, database_name: str) -> List[str]:
        return []

    def get_grants_to_database_role(self, database_name: str, role_name: str) -> List[Dict[str, Any]]:
        return []

    def get_grants_on_database_role(self, database_name: str, role_name: str) -> List[Dict[str, Any]]:
        return []

    def get_role_object_grants(self, role_name: str) -> List[Dict[str, Any]]:
        return []

    # -- statement construction: refuse --------------------------------

    def sql_create_database_role(self, database_name: str, role_name: str) -> str:
        raise NotImplementedError(UNSUPPORTED)

    def sql_grant_database_role_to_role(self, database_name: str, child_role: str, parent_role: str) -> str:
        raise NotImplementedError(UNSUPPORTED)

    def sql_grant_privilege_on_database(self, privilege: str, database_name: str, role_name: str) -> str:
        raise NotImplementedError(UNSUPPORTED)

    def sql_grant_privilege_on_all_schemas(
        self, privilege: str, database_name: str, role_name: str, revoke_current_grants: bool = False
    ) -> str:
        raise NotImplementedError(UNSUPPORTED)

    def sql_grant_privilege_on_all_objects(
        self, privilege: str, object_type: str, database_name: str, role_name: str
    ) -> str:
        raise NotImplementedError(UNSUPPORTED)

    def sql_grant_privilege_to_role(
        self, privilege: str, object_type: str, object_name: Optional[str], role_name: str
    ) -> str:
        raise NotImplementedError(UNSUPPORTED)

    def sql_revoke_privilege_from_role(
        self, privilege: str, object_type: str, object_name: Optional[str], role_name: str
    ) -> str:
        raise NotImplementedError(UNSUPPORTED)

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from src.domain.rbac.contracts import RBACExecutionGateway


class DatabricksRBACExecutionGateway(RBACExecutionGateway):
    """Dummy Databricks-backed RBAC executor for provider-isolation testing."""

    provider = "databricks"

    def __init__(self, session: Optional[Any] = None, role_repo: Optional[Any] = None) -> None:
        self.session = session
        self.role_repo = role_repo

    def create_account_role(self, role_name: str, comment: str = "") -> bool:
        return True

    def create_database_role(self, database_name: str, role_name: str, comment: str = "") -> bool:
        return True

    def grant_role_to_user(self, role_name: str, user_name: str) -> bool:
        return True

    def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
        return True

    def revoke_role_from_user(self, role_name: str, user_name: str) -> bool:
        return True

    def revoke_role_from_role(self, parent_role: str, child_role: str) -> bool:
        return True

    def delete_role(self, role_name: str) -> bool:
        return True

    def _would_create_cycle(self, parent_role: str, child_role: str) -> bool:
        return False

    def detect_circular_dependency(self, parent_role: str, child_role: str) -> Optional[str]:
        return None

    def _is_protected_role(self, role_name: str) -> bool:
        return False

    def validate_role_hierarchy(self, parent_role: str, child_role: str) -> List[str]:
        return []

    def get_actual_snowflake_roles(self) -> List[str]:
        return []

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        return {}

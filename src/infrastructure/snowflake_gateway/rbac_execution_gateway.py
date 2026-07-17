"""RBAC Snowflake Execution Gateway

Executes RBAC metadata (from control tables) as actual Snowflake role deployments.
Handles role creation, grants, revocation, and circular dependency detection.
"""

from typing import Dict, List, Optional, Set, Any
from src.domain.rbac.contracts import RBACExecutionGateway, RoleRepository
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient


class SnowflakeRBACExecutor(RBACExecutionGateway):
    """Execute RBAC operations against Snowflake"""

    SYSTEM_ROLES = {'ACCOUNTADMIN', 'SECURITYADMIN', 'USERADMIN', 'SYSADMIN', 'PUBLIC', 'ORGADMIN'}
    PROTECTED_ROLES = SYSTEM_ROLES

    def __init__(self, session: SnowflakeClient, role_repo: RoleRepository):
        """Initialize with Snowflake session and role repository for validation"""
        self.session = session
        self.role_repo = role_repo

    # =========================================================================
    # ROLE CREATION
    # =========================================================================

    def create_account_role(self, role_name: str, comment: str = "") -> bool:
        """Create account-level role in Snowflake"""
        try:
            if self._is_protected_role(role_name):
                raise ValueError(f"Cannot create protected role: {role_name}")

            comment_clause = f" COMMENT = '{comment}'" if comment else ""
            sql = f"CREATE ROLE IF NOT EXISTS {role_name}{comment_clause}"

            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to create role {role_name}: {str(e)}")
            return False

    def create_database_role(self, database_name: str, role_name: str,
                           comment: str = "") -> bool:
        """Create database-scoped role in Snowflake"""
        try:
            comment_clause = f" COMMENT = '{comment}'" if comment else ""
            sql = f"CREATE DATABASE ROLE IF NOT EXISTS {database_name}.{role_name}{comment_clause}"

            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to create database role {database_name}.{role_name}: {str(e)}")
            return False

    # =========================================================================
    # ROLE GRANTS & HIERARCHY
    # =========================================================================

    def grant_role_to_user(self, role_name: str, user_name: str) -> bool:
        """Grant role to user in Snowflake"""
        try:
            sql = f"GRANT ROLE {role_name} TO USER {user_name}"
            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to grant {role_name} to user {user_name}: {str(e)}")
            return False

    def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
        """Grant role to role (build hierarchy) in Snowflake"""
        try:
            # Check for circular dependency BEFORE executing
            if self._would_create_cycle(parent_role, child_role):
                raise ValueError(
                    f"Circular dependency detected: {parent_role} → {child_role} → ... → {parent_role}"
                )

            sql = f"GRANT ROLE {child_role} TO ROLE {parent_role}"
            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to grant {child_role} to role {parent_role}: {str(e)}")
            return False

    # =========================================================================
    # ROLE REVOCATION
    # =========================================================================

    def revoke_role_from_user(self, role_name: str, user_name: str) -> bool:
        """Revoke role from user"""
        try:
            sql = f"REVOKE ROLE {role_name} FROM USER {user_name}"
            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to revoke {role_name} from user {user_name}: {str(e)}")
            return False

    def revoke_role_from_role(self, parent_role: str, child_role: str) -> bool:
        """Revoke role from role (break hierarchy)"""
        try:
            sql = f"REVOKE ROLE {child_role} FROM ROLE {parent_role}"
            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to revoke {child_role} from role {parent_role}: {str(e)}")
            return False

    # =========================================================================
    # ROLE DELETION
    # =========================================================================

    def delete_role(self, role_name: str) -> bool:
        """Delete role from Snowflake"""
        try:
            if self._is_protected_role(role_name):
                raise ValueError(f"Cannot delete protected role: {role_name}")

            sql = f"DROP ROLE IF EXISTS {role_name}"
            self.session.execute(sql)
            return True

        except Exception as e:
            print(f"❌ Failed to delete role {role_name}: {str(e)}")
            return False

    # =========================================================================
    # CIRCULAR DEPENDENCY DETECTION
    # =========================================================================

    def _would_create_cycle(self, parent_role: str, child_role: str) -> bool:
        """Check if granting child_role to parent_role would create a cycle"""
        # Get all roles in the system
        all_roles = self.role_repo.find_all()
        role_parents = {r.role_name: r.parent_role_name for r in all_roles}

        # Traverse from child_role upward to see if we reach parent_role
        visited: Set[str] = set()
        current = child_role

        while current:
            if current == parent_role:
                # If child_role → ... → parent_role, then parent_role → child_role would create cycle
                return True

            if current in visited:
                # Already visited this node in this path; stop traversal
                break

            visited.add(current)
            current = role_parents.get(current)

        return False

    def detect_circular_dependency(self, parent_role: str, child_role: str) -> Optional[str]:
        """Detect and return description of circular dependency if present"""
        if self._would_create_cycle(parent_role, child_role):
            return f"Circular dependency: {parent_role} → {child_role} → ... → {parent_role}"
        return None

    # =========================================================================
    # PROTECTION & VALIDATION
    # =========================================================================

    def _is_protected_role(self, role_name: str) -> bool:
        """Check if role is system-protected"""
        return role_name.upper() in self.PROTECTED_ROLES

    def validate_role_hierarchy(self, parent_role: str, child_role: str) -> List[str]:
        """Validate role hierarchy before granting"""
        errors = []

        # Check for protected roles
        if self._is_protected_role(parent_role):
            errors.append(f"Cannot grant to protected role: {parent_role}")
        if self._is_protected_role(child_role):
            errors.append(f"Cannot use protected role as child: {child_role}")

        # Check for circular dependency
        if self._would_create_cycle(parent_role, child_role):
            errors.append(f"Circular dependency: {parent_role} → {child_role} creates cycle")

        # Check that parent role exists
        parent = self.role_repo.find_by_name(parent_role)
        if not parent:
            errors.append(f"Parent role not found: {parent_role}")

        # Check that child role exists
        child = self.role_repo.find_by_name(child_role)
        if not child:
            errors.append(f"Child role not found: {child_role}")

        return errors

    # =========================================================================
    # SNOWFLAKE EXECUTION HELPER
    # =========================================================================

    def get_actual_snowflake_roles(self) -> List[str]:
        """Query Snowflake for actual roles (used for drift detection)"""
        try:
            sql = "SHOW ROLES"
            cursor, error = self.session.execute(sql)

            if error:
                print(f"❌ Failed to fetch roles: {error}")
                return []

            roles = []
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    # row is a Row object (dict-like)
                    role_name = row.get('name') or row.get('NAME')
                    if role_name:
                        roles.append(str(role_name))
            return roles
        except Exception as e:
            print(f"❌ Failed to fetch roles from Snowflake: {str(e)}")
            return []

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Query Snowflake for actual role grants (parent → [children])"""
        try:
            sql = "SHOW GRANTS ON ROLE"
            cursor, error = self.session.execute(sql)

            if error:
                print(f"❌ Failed to fetch role hierarchy: {error}")
                return {}

            hierarchy = {}
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    # row is a Row object (dict-like)
                    granted_role = row.get('granted_on') or row.get('GRANTED_ON')
                    grantee = row.get('grantee_name') or row.get('GRANTEE_NAME')

                    if granted_role and grantee:
                        if grantee not in hierarchy:
                            hierarchy[grantee] = []
                        if str(granted_role) not in hierarchy[grantee]:
                            hierarchy[grantee].append(str(granted_role))

            return hierarchy
        except Exception as e:
            print(f"❌ Failed to fetch role hierarchy from Snowflake: {str(e)}")
            return {}

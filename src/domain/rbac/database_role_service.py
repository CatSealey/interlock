"""Database Role Governance Service - Logic for DDL generation and deployment"""

import logging
from typing import List, Dict
from src.domain.rbac.contracts import DatabaseRoleService, GovernanceRepository
from src.domain.rbac.governance_models import GovLayer, GovPrivilegeType

logger = logging.getLogger(__name__)

class DatabaseRoleServiceImpl(DatabaseRoleService):
    """
    Implementation of DatabaseRoleService.
    Calculates DDL plans based on control table metadata.
    """

    def __init__(self, repository: GovernanceRepository):
        self.repo = repository

    def calculate_deployment_plan(self, database_name: str) -> List[str]:
        """Compute the set of DDL statements for a specific database"""
        try:
            privileges = self.repo.get_privilege_matrix()
            hierarchy = self.repo.get_access_hierarchy()
            
            # For simplicity in this first version, we'll assume we manage all schemas in the DB
            # but we'll fetch them from the repo's client eventually if we want filter logic.
            # For now, let's just generate the DATABASE roles.
            
            ddl_statements = []
            
            # 1. Base DB Roles creation
            levels = sorted(list(set(p.access_level for p in privileges if p.layer == GovLayer.DATABASE or p.layer == GovLayer.SCHEMA)))
            
            for level in levels:
                role_name = f"{database_name}__DB_{level}"
                ddl_statements.append(f"CREATE DATABASE ROLE IF NOT EXISTS {database_name}.{role_name};")
            
            # 2. Assign Database-level privileges
            for priv in privileges:
                if priv.layer == GovLayer.DATABASE:
                    role_name = f"{database_name}__DB_{priv.access_level}"
                    if priv.privilege_type == GovPrivilegeType.DIRECT:
                        ddl_statements.append(f"GRANT {priv.privilege} ON DATABASE {database_name} TO DATABASE ROLE {database_name}.{role_name};")

            # 3. Assign Database-level hierarchy (Database Role to Database Role)
            for node in hierarchy:
                if node.layer == GovLayer.DATABASE and node.parent_layer == "DATABASE":
                    child_role = f"{database_name}.{database_name}__DB_{node.access_level}"
                    parent_role = f"{database_name}.{database_name}__DB_{node.parent_access_level}"
                    ddl_statements.append(f"GRANT DATABASE ROLE {child_role} TO DATABASE ROLE {parent_role};")
            
            return ddl_statements

        except Exception as e:
            logger.error(f"Failed to calculate deployment plan: {str(e)}")
            return []

    def deploy_database_governance(self, database_name: str) -> bool:
        """Execute the deployment plan for a specific database"""
        try:
            plan = self.calculate_deployment_plan(database_name)
            if not plan:
                return False
                
            # If using a repository that has execute_ddl, use it
            # For now we'll assume the client is reachable via repo.client
            # This is a bit of a shortcut.
            client = getattr(self.repo, 'client', None)
            if not client:
                return False
                
            for sql in plan:
                client.execute(sql)
            
            return True
        except Exception as e:
            logger.error(f"Failed to deploy database governance: {str(e)}")
            return False

    def get_actual_snowflake_roles(self) -> List[str]:
        """Fetch all account roles currently in Snowflake"""
        client = getattr(self.repo, 'client', None)
        if not client:
            return []
        try:
            results = client.execute("SHOW ROLES")
            return [r[1] for r in results]
        except Exception:
            return []

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Fetch current PARENT -> [CHILDREN] hierarchy from Snowflake"""
        # This is a complex query handled in the primary executor
        # We redirect to the executor instance if needed, or return empty
        return {}

    def verify_database_roles(self, database_name: str) -> bool:
        """Verify that all required standardized roles exist in the database"""
        try:
            # Get the roles that should exist
            privileges = self.repo.get_privilege_matrix()
            expected_levels = sorted(list(set(
                p.access_level for p in privileges
                if p.layer == GovLayer.DATABASE or p.layer == GovLayer.SCHEMA
            )))

            # Get the client to query actual roles
            client = getattr(self.repo, 'client', None)
            if not client:
                logger.warning(f"No client available to verify roles for {database_name}")
                return False

            # Check if each expected role exists
            cursor, err = client.execute(f"SHOW DATABASE ROLES IN {database_name}")
            if err:
                logger.warning(f"Error querying database roles in {database_name}: {err}")
                return False

            if not cursor:
                return False

            actual_roles = set()
            for row in cursor.fetchall():
                # SHOW DATABASE ROLES returns role names in the result
                role_name = row.get('name') or row.get('NAME')
                if role_name:
                    actual_roles.add(role_name.lower())

            # Check if all expected roles exist
            for level in expected_levels:
                expected_role = f"{database_name}__db_{level}".lower()
                if expected_role not in actual_roles:
                    logger.warning(f"Missing expected role {expected_role} in {database_name}")
                    return False

            return True
        except Exception as e:
            logger.error(f"Error verifying database roles for {database_name}: {str(e)}")
            return False

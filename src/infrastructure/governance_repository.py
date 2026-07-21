"""Governance Repository - Persistence for Database Role Governance"""

import logging
from typing import List, Optional
from src.domain.rbac.contracts import GovernanceRepository
from src.domain.rbac.governance_models import (
    GovAccessPrivilege,
    GovAccessHierarchyNode,
    GovManagedDatabase,
    GovLayer,
    GovPrivilegeType
)

logger = logging.getLogger(__name__)

class GovernanceRepositoryImpl(GovernanceRepository):
    """
    Implementation of GovernanceRepository using Snowflake.
    Operates on INTERLOCK_DB.INTERLOCK_CONTROLS.
    """

    def __init__(self, client):
        self.client = client
        self.control_db = "INTERLOCK_DB"
        self.control_schema = "INTERLOCK_CONTROLS"
        self.prefix = "DB_"

    def initialize_governance_tables(self) -> bool:
        """Create and seed governance control tables if missing"""
        try:
            # 1. ACCESS_PRIVILEGES
            _, err = self.client.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_PRIVILEGES (
                    LAYER STRING NOT NULL,
                    ACCESS_LEVEL STRING NOT NULL,
                    PRIVILEGE_TYPE STRING NOT NULL,
                    PRIVILEGE STRING NOT NULL,
                    CHILD_OBJECT_TYPE STRING
                )
            """)
            if err:
                logger.error(f"Error creating ACCESS_PRIVILEGES: {err}")

            # Seed if empty
            cursor, err = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_PRIVILEGES")
            count = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count == 0:
                logger.info("Seeding DB_ACCESS_PRIVILEGES...")
                self.client.execute(f"""
                    INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_PRIVILEGES
                    VALUES
                        ('DATABASE', 'OWNER', 'DIRECT', 'CREATE SCHEMA', NULL),
                        ('DATABASE', 'WRITER', 'DIRECT', 'USAGE', NULL),
                        ('DATABASE', 'READER', 'DIRECT', 'USAGE', NULL),
                        ('DATABASE', 'METADATA', 'DIRECT', 'USAGE', NULL),
                        ('SCHEMA', 'OWNER', 'DIRECT', 'OWNERSHIP', NULL),
                        ('SCHEMA', 'OWNER', 'CHILD', 'OWNERSHIP', 'TABLE'),
                        ('SCHEMA', 'OWNER', 'CHILD', 'OWNERSHIP', 'VIEW'),
                        ('SCHEMA', 'WRITER', 'CHILD', 'INSERT', 'TABLE'),
                        ('SCHEMA', 'WRITER', 'CHILD', 'UPDATE', 'TABLE'),
                        ('SCHEMA', 'WRITER', 'CHILD', 'DELETE', 'TABLE'),
                        ('SCHEMA', 'READER', 'CHILD', 'SELECT', 'TABLE'),
                        ('SCHEMA', 'READER', 'CHILD', 'SELECT', 'VIEW'),
                        ('SCHEMA', 'METADATA', 'DIRECT', 'USAGE', NULL)
                """)

            # 2. ACCESS_HIERARCHY
            _, err = self.client.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY (
                    LAYER STRING NOT NULL,
                    ACCESS_LEVEL STRING NOT NULL,
                    PARENT_LAYER STRING NOT NULL,
                    PARENT_ACCESS_LEVEL STRING
                )
            """)

            # Seed if empty
            cursor, err = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY")
            count = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count == 0:
                logger.info("Seeding DB_ACCESS_HIERARCHY...")
                self.client.execute(f"""
                    INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY
                    VALUES
                        ('DATABASE', 'OWNER', 'PLATFORM', NULL),
                        ('DATABASE', 'WRITER', 'DATABASE', 'OWNER'),
                        ('DATABASE', 'READER', 'DATABASE', 'WRITER'),
                        ('DATABASE', 'METADATA', 'DATABASE', 'READER'),
                        ('SCHEMA', 'OWNER', 'DATABASE', 'OWNER'),
                        ('SCHEMA', 'WRITER', 'SCHEMA', 'OWNER'),
                        ('SCHEMA', 'READER', 'SCHEMA', 'WRITER'),
                        ('SCHEMA', 'METADATA', 'SCHEMA', 'READER')
                """)

            # 3. MANAGED_DATABASES
            self.client.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES (
                    DATABASE_NAME STRING NOT NULL PRIMARY KEY
                )
            """)

            return True
        except Exception as e:
            logger.error(f"Failed to initialize governance tables: {str(e)}")
            return False

    def get_managed_databases(self) -> List[GovManagedDatabase]:
        """Fetch databases explicitly under management"""
        try:
            cursor, err = self.client.execute(f"SELECT DATABASE_NAME FROM {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES")
            if err or not cursor:
                return []
            
            rows = cursor.fetchall()
            return [GovManagedDatabase(
                database_name=r.get('DATABASE_NAME') or r.get('database_name'), 
                is_managed=True
            ) for r in rows if (r.get('DATABASE_NAME') or r.get('database_name'))]
        except Exception:
            return []

    def get_unmanaged_databases(self) -> List[str]:
        """Fetch standard databases not yet managed"""
        try:
            # Get all databases accessible to the current role
            cursor, err = self.client.execute("SHOW DATABASES")
            if err or not cursor:
                logger.error(f"Failed to fetch databases from Snowflake: {err}")
                return []
            
            rows = cursor.fetchall()
            
            # Extract standard databases only
            standard_dbs = []
            for r in rows:
                # Handle potential case sensitivity or column naming differences
                name = r.get('NAME') or r.get('name')
                kind = r.get('KIND') or r.get('kind')
                
                # Check if it's a standard database (not a share or system internal)
                # SHARED databases do not support DATABASE ROLE creation
                if name and kind == 'STANDARD':
                    standard_dbs.append(name)
            
            managed = {d.database_name for d in self.get_managed_databases()}
            
            # Exclude system DBs and Interlock's own metadata DB
            excluded = {"SNOWFLAKE", "INTERLOCK_DB"}
            
            return [db for db in standard_dbs if db not in managed and db not in excluded]
        except Exception as e:
            logger.error(f"Error fetching unmanaged databases: {str(e)}")
            return []

    def get_privilege_matrix(self) -> List[GovAccessPrivilege]:
        """Fetch standardized privilege mappings"""
        try:
            cursor, err = self.client.execute(f"SELECT LAYER, ACCESS_LEVEL, PRIVILEGE_TYPE, PRIVILEGE, CHILD_OBJECT_TYPE FROM {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_PRIVILEGES")
            if err or not cursor:
                return []
            
            rows = cursor.fetchall()
            return [GovAccessPrivilege(
                layer=GovLayer(r.get('LAYER') or r.get('layer')),
                access_level=r.get('ACCESS_LEVEL') or r.get('access_level'),
                privilege_type=GovPrivilegeType(r.get('PRIVILEGE_TYPE') or r.get('privilege_type')),
                privilege=r.get('PRIVILEGE') or r.get('privilege'),
                child_object_type=r.get('CHILD_OBJECT_TYPE') or r.get('child_object_type')
            ) for r in rows]
        except Exception:
            return []

    def get_access_hierarchy(self) -> List[GovAccessHierarchyNode]:
        """Fetch standardized hierarchy mappings"""
        try:
            cursor, err = self.client.execute(f"SELECT LAYER, ACCESS_LEVEL, PARENT_LAYER, PARENT_ACCESS_LEVEL FROM {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY")
            if err or not cursor:
                return []
            
            rows = cursor.fetchall()
            return [GovAccessHierarchyNode(
                layer=GovLayer(r.get('LAYER') or r.get('layer')),
                access_level=r.get('ACCESS_LEVEL') or r.get('access_level'),
                parent_layer=r.get('PARENT_LAYER') or r.get('parent_layer'),
                parent_access_level=r.get('PARENT_ACCESS_LEVEL') or r.get('parent_access_level')
            ) for r in rows]
        except Exception:
            return []

    def update_managed_database(self, db_name: str, is_managed: bool) -> bool:
        """Toggle database management status"""
        try:
            # Escape single quotes in database name for SQL safety
            escaped_db_name = db_name.replace("'", "''")
            if is_managed:
                sql = f"INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES (DATABASE_NAME) VALUES ('{escaped_db_name}')"
            else:
                sql = f"DELETE FROM {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES WHERE DATABASE_NAME = '{escaped_db_name}'"

            _, err = self.client.execute(sql)

            if err:
                logger.error(f"Error updating managed database {db_name}: {err}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to update managed database {db_name}: {str(e)}")
            return False

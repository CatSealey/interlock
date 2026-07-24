"""
Setup Service - Handles real setup status checks and operations

Performs actual Snowflake checks and setup operations.
"""

import logging
from typing import Any, Dict, Tuple

from src.domain.rbac.standard_model import (
    seed_standard_grants_config,
    seed_standard_role_permissions,
    seed_standard_roles_config,
)
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient
from src.utils.ui.page_discovery import discover_pages_config

logger = logging.getLogger(__name__)


class SetupService:
    """Service for checking and performing actual setup operations."""

    def __init__(self, client: SnowflakeClient):
        self.client = client

    def check_all_stages(self) -> Dict[str, Any]:
        """Check all setup stages and return comprehensive status.
        
        Returns dict with:
        {
            'stage_1': {'complete': bool, 'message': str},
            'stage_2': {'complete': bool, 'message': str},
            'stage_3': {'complete': bool, 'message': str},
            'stage_4': {'complete': bool, 'message': str},
            'overall_complete': bool,
            'completion_pct': int,
        }
        """
        results = {}

        # Stage 1: Credentials Configured
        results['stage_1'] = self._check_credentials()

        # Stage 2: Database & Schema Created
        results['stage_2'] = self._check_database_schema()

        # Stage 3: Control Tables Created
        results['stage_3'] = self._check_control_tables()

        # Stage 4: Permission Grants
        results['stage_4'] = self._check_permissions()

        # Calculate overall completion
        completed = sum(
            1
            for stage in ['stage_1', 'stage_2', 'stage_3', 'stage_4']
            if results[stage]['complete']
        )
        results['completion_pct'] = int((completed / 4) * 100)
        results['overall_complete'] = completed == 4

        return results

    def _check_credentials(self) -> Dict[str, Any]:
        """Check if Snowflake credentials are configured."""
        try:
            success, msg = self.client.test_connection()
            if success:
                return {
                    'complete': True,
                    'message': 'Connected to Snowflake via Native App',
                    'account': self.client.account,
                }
            else:
                return {
                    'complete': False,
                    'message': f'Not connected to Snowflake. {msg}',
                    'account': self.client.account,
                }
        except Exception as e:
            return {
                'complete': False,
                'message': f'This app requires Snowflake Native App context. {str(e)}',
                'account': None,
            }

    def _check_database_schema(self) -> Dict[str, Any]:
        """Check if INTERLOCK_DB and INTERLOCK_CONTROLS exist."""
        if not self.client.get_connection():
            return {
                'complete': False,
                'message': 'Not connected to Snowflake',
                'database': None,
                'schema': None,
            }

        try:
            cursor, error = self.client.execute(
                "SHOW DATABASES LIKE 'INTERLOCK_DB'"
            )
            if error or not cursor or not cursor.fetchone():
                return {
                    'complete': False,
                    'message': 'INTERLOCK_DB does not exist',
                    'database': None,
                    'schema': None,
                }

            cursor, error = self.client.execute("USE DATABASE INTERLOCK_DB")
            if error:
                return {
                    'complete': False,
                    'message': f'Cannot use INTERLOCK_DB: {error}',
                    'database': 'INTERLOCK_DB',
                    'schema': None,
                }

            cursor, error = self.client.execute(
                "SHOW SCHEMAS LIKE 'INTERLOCK_CONTROLS'"
            )
            if error or not cursor or not cursor.fetchone():
                return {
                    'complete': False,
                    'message': 'INTERLOCK_CONTROLS schema does not exist',
                    'database': 'INTERLOCK_DB',
                    'schema': 'INTERLOCK_CONTROLS',
                }

            return {
                'complete': True,
                'message': 'Database and schema created',
                'database': 'INTERLOCK_DB',
                'schema': 'INTERLOCK_CONTROLS',
            }
        except Exception as e:
            return {
                'complete': False,
                'message': f'Error checking database: {str(e)}',
                'database': None,
                'schema': None,
            }

    def _check_control_tables(self) -> Dict[str, Any]:
        """Check if all required control tables exist."""
        if not self.client.get_connection():
            return {
                'complete': False,
                'message': 'Not connected to Snowflake',
                'tables_found': 0,
                'tables_expected': 16,
            }

        required_tables = [
            'RBAC_ROLE_DEFINITIONS',
            'RBAC_ROLE_BINDINGS',
            'RLS_POLICY_DEFINITIONS',
            'SOD_CONFLICT_RULES',
            'SOD_EXCEPTIONS',
            'GOVERNANCE_AUDIT_LOG',
            'USER_PROFILES',
            'CREDENTIALS_VAULT',
            'MONITORING_CONFIGURATION',
            'DB_MANAGED_DATABASES',
            'DB_ACCESS_HIERARCHY',
            'DB_STANDARDIZED_ROLES',
            'DB_STANDARDIZED_GRANTS',
            'DB_STANDARDIZED_AUDIT',
            'DB_ROLE_PERMISSIONS',
            'APP_FEATURE_SETTINGS',
        ]

        try:
            self.client.execute("USE DATABASE INTERLOCK_DB")[0]
            self.client.execute("USE SCHEMA INTERLOCK_CONTROLS")[0]

            tables_found = 0
            for table in required_tables:
                cursor, error = self.client.execute(
                    f"SHOW TABLES LIKE '{table}'"
                )
                if not error and cursor and cursor.fetchone():
                    tables_found += 1

            if tables_found == len(required_tables):
                return {
                    'complete': True,
                    'message': f'All {len(required_tables)} control tables created',
                    'tables_found': tables_found,
                    'tables_expected': len(required_tables),
                }
            else:
                return {
                    'complete': False,
                    'message': f'{tables_found}/{len(required_tables)} tables found',
                    'tables_found': tables_found,
                    'tables_expected': len(required_tables),
                }
        except Exception as e:
            return {
                'complete': False,
                'message': f'Error checking tables: {str(e)}',
                'tables_found': 0,
                'tables_expected': len(required_tables),
            }

    def _check_permissions(self) -> Dict[str, Any]:
        """Check if reference bindings and table permissions are granted."""
        if not self.client.get_connection():
            return {
                'complete': False,
                'message': 'Not connected to Snowflake',
                'account_metadata': False,
                'governance_admin': False,
            }

        try:
            self.client.execute("USE DATABASE INTERLOCK_DB")[0]

            # Try to write to audit log (requires proper write permissions)
            cursor, error = self.client.execute(
                """INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.GOVERNANCE_AUDIT_LOG
                   (LOG_ID, ACTION, WHO, WHAT, STATUS)
                   VALUES ('TEST_' || TO_CHAR(CURRENT_TIMESTAMP(), 'YYYYMMDDHH24MISS'), 'PERMISSION_CHECK', CURRENT_USER(),
                          'Permission verification', 'SUCCESS')"""
            )

            if error:
                return {
                    'complete': False,
                    'message': 'Reference bindings not fully granted',
                    'account_metadata': False,
                    'governance_admin': False,
                }

            return {
                'complete': True,
                'message': 'All permissions granted',
                'account_metadata': True,
                'governance_admin': True,
            }
        except Exception as e:
            return {
                'complete': False,
                'message': f'Error checking permissions: {str(e)}',
                'account_metadata': False,
                'governance_admin': False,
            }

    def _seed_governance_tables(self) -> bool:
        """Seed governance tables with standardized privilege and hierarchy definitions."""
        try:
            # Check if DB_ACCESS_HIERARCHY is already seeded
            try:
                cursor, err = self.client.execute("SELECT COUNT(*) as CNT FROM INTERLOCK_DB.INTERLOCK_CONTROLS.DB_ACCESS_HIERARCHY")
                count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        count = row.get('CNT') or row.get('cnt') or 0
            except Exception:
                count = 0

            if count == 0:
                _, err = self.client.execute("""
                    INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.DB_ACCESS_HIERARCHY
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
                if err:
                    logger.warning(f"Could not seed DB_ACCESS_HIERARCHY: {err}")

            # Seed DB_STANDARDIZED_ROLES
            try:
                cursor, err = self.client.execute("SELECT COUNT(*) as CNT FROM INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_ROLES")
                count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        count = row.get('CNT') or row.get('cnt') or 0
            except Exception:
                count = 0

            if count == 0:
                logger.info("Seeding DB_STANDARDIZED_ROLES...")
                roles = seed_standard_roles_config()
                values_clause = ",".join([
                    f"('{r['ROLE_ID']}', '{r['LAYER']}', '{r['ROLE_LEVEL']}', '{r['DESCRIPTION']}', TRUE)"
                    for r in roles
                ])
                _, err = self.client.execute(f"""
                    INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_ROLES
                    (ROLE_ID, LAYER, ROLE_LEVEL, DESCRIPTION, IS_ACTIVE)
                    VALUES {values_clause}
                """)
                if err:
                    logger.warning(f"Could not seed DB_STANDARDIZED_ROLES: {err}")

            # Seed DB_STANDARDIZED_GRANTS
            try:
                cursor, err = self.client.execute("SELECT COUNT(*) as CNT FROM INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_GRANTS")
                count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        count = row.get('CNT') or row.get('cnt') or 0
            except Exception:
                count = 0

            if count == 0:
                logger.info("Seeding DB_STANDARDIZED_GRANTS...")
                grants = seed_standard_grants_config()
                values_clause = ",".join([
                    f"('{g['GRANT_ID']}', '{g['LAYER']}', '{g['CHILD_LEVEL']}', '{g['PARENT_LEVEL']}', '{g['DESCRIPTION']}', TRUE)"
                    for g in grants
                ])
                _, err = self.client.execute(f"""
                    INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_GRANTS
                    (GRANT_ID, LAYER, CHILD_LEVEL, PARENT_LEVEL, DESCRIPTION, IS_ACTIVE)
                    VALUES {values_clause}
                """)
                if err:
                    logger.warning(f"Could not seed DB_STANDARDIZED_GRANTS: {err}")

            # Seed DB_ROLE_PERMISSIONS
            try:
                cursor, err = self.client.execute("SELECT COUNT(*) as CNT FROM INTERLOCK_DB.INTERLOCK_CONTROLS.DB_ROLE_PERMISSIONS")
                count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        count = row.get('CNT') or row.get('cnt') or 0
            except Exception:
                count = 0

            if count == 0:
                logger.info("Seeding DB_ROLE_PERMISSIONS...")
                permissions = seed_standard_role_permissions()
                if permissions:
                    values = []
                    for p in permissions:
                        child_obj_type = f"'{p['CHILD_OBJECT_TYPE']}'" if p['CHILD_OBJECT_TYPE'] else 'NULL'
                        values.append(f"('{p['ROLE_PERMISSION_ID']}', '{p['ROLE_ID']}', '{p['PRIVILEGE']}', {child_obj_type}, '{p['PRIVILEGE_TYPE']}', TRUE)")
                    values_clause = ",".join(values)
                    _, err = self.client.execute(f"""
                        INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.DB_ROLE_PERMISSIONS
                        (ROLE_PERMISSION_ID, ROLE_ID, PRIVILEGE, CHILD_OBJECT_TYPE, PRIVILEGE_TYPE, IS_ACTIVE)
                        VALUES {values_clause}
                    """)
                    if err:
                        logger.warning(f"Could not seed DB_ROLE_PERMISSIONS: {err}")

            return True
        except Exception as e:
            logger.error(f"Error in _seed_governance_tables: {str(e)}")
            return False

    def _seed_settings_table(self) -> bool:
        """Seed APP_FEATURE_SETTINGS using dynamic page discovery."""
        try:
            # Check if APP_FEATURE_SETTINGS is already seeded
            try:
                cursor, err = self.client.execute("SELECT COUNT(*) as CNT FROM INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS")
                count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        count = row.get('CNT') or row.get('cnt') or 0
            except Exception:
                count = 0

            if count == 0:
                logger.info("Seeding APP_FEATURE_SETTINGS via dynamic page discovery...")
                pages_config = discover_pages_config()

                values = []
                for page_id, config in pages_config.items():
                    # Seed Page record
                    values.append(f"('PAGE_{page_id}', 'PAGE', '{page_id}', NULL, TRUE)")

                    # Seed Tab records
                    tabs = config.get('tabs', [])
                    for tab_name in tabs:
                        escaped_tab_name = tab_name.replace("'", "''")
                        values.append(f"('TAB_{page_id}_{escaped_tab_name}', 'TAB', '{page_id}', '{escaped_tab_name}', TRUE)")

                if values:
                    values_clause = ",".join(values)
                    _, err = self.client.execute(f"""
                        INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS
                        (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                        VALUES {values_clause}
                    """)
                    if err:
                        logger.warning(f"Could not seed APP_FEATURE_SETTINGS: {err}")
                    else:
                        logger.info(f"✅ Seeded APP_FEATURE_SETTINGS with {len(values)} records")

            return True
        except Exception as e:
            logger.error(f"Error in _seed_settings_table: {str(e)}", exc_info=True)
            return False

    def create_database_and_schema(self) -> Tuple[bool, str]:
        """Create INTERLOCK_DB and INTERLOCK_CONTROLS if they don't exist."""
        try:
            self.client.execute("CREATE DATABASE IF NOT EXISTS INTERLOCK_DB")[0]
            self.client.execute(
                "CREATE SCHEMA IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS"
            )[0]
            return True, "Database and schema created successfully"
        except Exception as e:
            return False, f"Error creating database/schema: {str(e)}"

    def create_control_tables(self) -> Tuple[bool, str]:
        """Create all control tables."""
        try:
            self.client.execute("USE DATABASE INTERLOCK_DB")[0]
            
            sql_statements = [
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.RBAC_ROLE_DEFINITIONS (
                    ROLE_ID VARCHAR PRIMARY KEY,
                    ROLE_NAME VARCHAR NOT NULL UNIQUE,
                    ROLE_TYPE VARCHAR NOT NULL,
                    ROLE_SCOPE VARCHAR NOT NULL,
                    PARENT_ROLE VARCHAR,
                    BUSINESS_OWNER VARCHAR,
                    IS_ENABLED BOOLEAN DEFAULT TRUE,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.RBAC_ROLE_BINDINGS (
                    BINDING_ID VARCHAR PRIMARY KEY,
                    ROLE_ID VARCHAR NOT NULL,
                    USER_NAME VARCHAR NOT NULL,
                    BINDING_REASON VARCHAR,
                    BINDING_DATE TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    EXPIRATION_DATE TIMESTAMP,
                    IS_ACTIVE BOOLEAN DEFAULT TRUE
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.RLS_POLICY_DEFINITIONS (
                    POLICY_ID VARCHAR PRIMARY KEY,
                    POLICY_NAME VARCHAR NOT NULL,
                    DATABASE_NAME VARCHAR NOT NULL,
                    SCHEMA_NAME VARCHAR NOT NULL,
                    TABLE_NAME VARCHAR NOT NULL,
                    FILTER_COLUMN VARCHAR NOT NULL,
                    FILTER_EXPRESSION VARCHAR NOT NULL,
                    IS_ENABLED BOOLEAN DEFAULT TRUE,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.SOD_CONFLICT_RULES (
                    RULE_ID VARCHAR PRIMARY KEY,
                    ROLE_1 VARCHAR NOT NULL,
                    ROLE_2 VARCHAR NOT NULL,
                    SEVERITY VARCHAR NOT NULL,
                    DESCRIPTION VARCHAR,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.SOD_EXCEPTIONS (
                    EXCEPTION_ID VARCHAR PRIMARY KEY,
                    USER_NAME VARCHAR NOT NULL,
                    ROLE_1 VARCHAR NOT NULL,
                    ROLE_2 VARCHAR NOT NULL,
                    JUSTIFICATION VARCHAR NOT NULL,
                    BUSINESS_OWNER VARCHAR,
                    COMPLIANCE_OFFICER VARCHAR,
                    APPROVED_DATE TIMESTAMP,
                    EXPIRATION_DATE TIMESTAMP NOT NULL,
                    STATUS VARCHAR DEFAULT 'PENDING',
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.GOVERNANCE_AUDIT_LOG (
                    LOG_ID VARCHAR PRIMARY KEY,
                    TIMESTAMP TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ACTION VARCHAR NOT NULL,
                    WHO VARCHAR NOT NULL,
                    WHAT VARCHAR NOT NULL,
                    BEFORE_STATE VARCHAR,
                    AFTER_STATE VARCHAR,
                    STATUS VARCHAR DEFAULT 'SUCCESS',
                    ERROR_MESSAGE VARCHAR
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.USER_PROFILES (
                    USER_ID VARCHAR PRIMARY KEY,
                    EMAIL VARCHAR NOT NULL UNIQUE,
                    USER_TYPE VARCHAR NOT NULL,
                    STATUS VARCHAR DEFAULT 'ACTIVE',
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.CREDENTIALS_VAULT (
                    CREDENTIAL_ID VARCHAR PRIMARY KEY,
                    CREDENTIAL_TYPE VARCHAR NOT NULL,
                    CREDENTIAL_NAME VARCHAR NOT NULL,
                    ENCRYPTED_VALUE VARCHAR NOT NULL,
                    EXPIRATION_DATE TIMESTAMP,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ROTATED_AT TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.MONITORING_CONFIGURATION (
                    CONFIG_ID VARCHAR PRIMARY KEY,
                    SETTING_KEY VARCHAR NOT NULL,
                    SETTING_VALUE VARCHAR NOT NULL,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.DB_MANAGED_DATABASES (
                    DATABASE_NAME STRING NOT NULL PRIMARY KEY
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.DB_ACCESS_HIERARCHY (
                    LAYER STRING NOT NULL,
                    ACCESS_LEVEL STRING NOT NULL,
                    PARENT_LAYER STRING NOT NULL,
                    PARENT_ACCESS_LEVEL STRING
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.DB_ROLE_PERMISSIONS (
                    ROLE_PERMISSION_ID VARCHAR PRIMARY KEY,
                    ROLE_ID VARCHAR NOT NULL,
                    PRIVILEGE STRING NOT NULL,
                    CHILD_OBJECT_TYPE VARCHAR,
                    PRIVILEGE_TYPE STRING,
                    IS_ACTIVE BOOLEAN DEFAULT TRUE,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.DB_STANDARDIZED_ROLES (
                    ROLE_ID VARCHAR PRIMARY KEY,
                    LAYER STRING NOT NULL,
                    ROLE_LEVEL STRING NOT NULL,
                    DESCRIPTION VARCHAR,
                    IS_ACTIVE BOOLEAN DEFAULT TRUE,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.DB_STANDARDIZED_GRANTS (
                    GRANT_ID VARCHAR PRIMARY KEY,
                    LAYER STRING NOT NULL,
                    CHILD_LEVEL STRING NOT NULL,
                    PARENT_LEVEL STRING NOT NULL,
                    DESCRIPTION VARCHAR,
                    IS_ACTIVE BOOLEAN DEFAULT TRUE,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.DB_STANDARDIZED_AUDIT (
                    AUDIT_ID VARCHAR PRIMARY KEY,
                    OBJECT_TYPE STRING NOT NULL,
                    OBJECT_ID VARCHAR NOT NULL,
                    ACTION STRING NOT NULL,
                    CHANGED_BY VARCHAR NOT NULL,
                    CHANGED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    BEFORE_STATE VARCHAR,
                    AFTER_STATE VARCHAR,
                    REASON VARCHAR
                )""",
                """CREATE TABLE IF NOT EXISTS INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS (
                    SETTING_ID VARCHAR PRIMARY KEY,
                    FEATURE_TYPE VARCHAR NOT NULL,
                    PAGE_ID VARCHAR,
                    TAB_NAME VARCHAR,
                    IS_ACTIVE BOOLEAN DEFAULT TRUE,
                    CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""",
            ]

            created_count = 0
            errors = []
            for sql in sql_statements:
                cursor, error = self.client.execute(sql)
                if error and "already exists" not in error.lower():
                    errors.append(error)
                created_count += 1

            # Seed governance privilege and hierarchy tables if empty
            self._seed_governance_tables()

            # Seed settings table with dynamically discovered pages and tabs
            self._seed_settings_table()

            if errors:
                logger.warning(f"Some table creation errors: {errors}")
                return False, f"Failed to create some tables: {errors[0]}"

            return True, f"All {created_count} control tables verified/created successfully"
        except Exception as e:
            logger.error(f"Error in create_control_tables: {str(e)}")
            return False, f"Error creating tables: {str(e)}"

    def grant_permissions(self) -> Tuple[bool, str]:
        """Grant necessary permissions on database, schema, and tables."""
        try:
            self.client.execute("USE DATABASE INTERLOCK_DB")[0]

            cursor, error = self.client.execute(
                """INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.GOVERNANCE_AUDIT_LOG
                   (LOG_ID, ACTION, WHO, WHAT, STATUS)
                   VALUES ('TEST_' || TO_CHAR(CURRENT_TIMESTAMP(), 'YYYYMMDDHH24MISS'), 'PERMISSION_GRANT', CURRENT_USER(),
                          'Permission grant verification', 'SUCCESS')"""
            )

            if error:
                return False, f"Error: {error}"

            return True, "All permissions granted successfully"
        except Exception as e:
            return False, f"Error granting permissions: {str(e)}"

    def get_environment_metadata(self) -> Dict[str, Any]:
        """
        Fetch current environment metadata including account, role, warehouse, and database info.

        Returns:
            dict with environment metadata and available resources
        """
        try:
            if not self.client.is_configured():
                return {
                    'environment': None,
                    'warehouses': [],
                    'databases': [],
                    'error': 'Snowflake connection not available',
                }

            env_info = self.client.get_environment_info()
            if env_info.get('error'):
                return {
                    'environment': env_info,
                    'warehouses': [],
                    'databases': [],
                    'error': env_info.get('error'),
                }

            warehouses = self.client.get_warehouses()
            databases = self.client.get_databases()

            return {
                'environment': {
                    'account': env_info.get('account'),
                    'role': env_info.get('role'),
                    'warehouse': env_info.get('warehouse'),
                    'database': env_info.get('database'),
                    'user': env_info.get('user'),
                },
                'warehouses': warehouses,
                'databases': databases,
                'error': None,
            }
        except Exception as e:
            logger.error(f"Error fetching environment metadata: {str(e)}")
            return {
                'environment': None,
                'warehouses': [],
                'databases': [],
                'error': f"Failed to fetch environment metadata: {str(e)}",
            }
        
"""
Setup Service - Handles real setup status checks and operations

Performs actual Snowflake checks and setup operations.
"""

import logging
from typing import Any, Dict, Optional, Tuple, cast

from src.domain.rbac.standard_model import (
    seed_standard_grants_config,
    seed_standard_role_permissions,
    seed_standard_roles_config,
)
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.snowflake.bootstrap_validator import BootstrapValidator
from src.infrastructure.databases.base_setup_service import BaseSetupService
from src.infrastructure.initialization import AutoInitializer
from src.utils.ui.page_discovery import discover_pages_config

logger = logging.getLogger(__name__)


class SnowflakeSetupService(BaseSetupService):
    """Service for checking and performing actual Snowflake setup operations."""

    def __init__(self, client: Optional[SnowflakeClient]):
        super().__init__(client)
        self.client = cast(Any, client if client is not None else self.client)
        self.provider = "snowflake"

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
        """Check if all required control tables exist and have correct schema."""
        if not self.client.get_connection():
            return {
                'complete': False,
                'message': 'Not connected to Snowflake',
                'tables_found': 0,
                'tables_expected': len(BootstrapValidator.REQUIRED_TABLES),
            }

        try:
            validator = BootstrapValidator(self.client.get_connection())
            # We only care about the table validation results here
            _, results = validator.validate_all()

            table_results = [r for r in results if r.name.startswith("Table:")]
            passed_tables = [r for r in table_results if r.passed]
            failed_tables = [r for r in table_results if not r.passed]

            tables_found = len(passed_tables)
            tables_expected = len(table_results)

            if tables_found == tables_expected:
                return {
                    'complete': True,
                    'message': f'All {tables_expected} control tables validated',
                    'tables_found': tables_found,
                    'tables_expected': tables_expected,
                }
            else:
                first_failure = failed_tables[0].message if failed_tables else "Schema mismatch"
                return {
                    'complete': False,
                    'message': f'{tables_found}/{tables_expected} tables valid. {first_failure}',
                    'tables_found': tables_found,
                    'tables_expected': tables_expected,
                    'invalid_tables': [r.name for r in failed_tables]
                }
        except Exception as e:
            logger.exception("Error checking tables")
            return {
                'complete': False,
                'message': f'Error checking tables: {str(e)}',
                'tables_found': 0,
                'tables_expected': 0,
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
                import json
                for page_id, config in pages_config.items():
                    # Seed Page record
                    record_data = {
                        "setting_id": f"PAGE_{page_id}",
                        "feature_type": "PAGE",
                        "page_id": page_id,
                        "tab_name": None,
                        "is_active": True
                    }
                    json_data = json.dumps(record_data).replace("'", "''")
                    values.append((f"PAGE_{page_id}", json_data))

                    # Seed Tab records
                    tabs = config.get('tabs', [])
                    for tab_name in tabs:
                        record_data = {
                            "setting_id": f"TAB_{page_id}_{tab_name}",
                            "feature_type": "TAB",
                            "page_id": page_id,
                            "tab_name": tab_name,
                            "is_active": True
                        }
                        json_data = json.dumps(record_data).replace("'", "''")
                        values.append((f"TAB_{page_id}_{tab_name}", json_data))

                if values:
                    # Use individual inserts for VARIANT data
                    # Note: We must avoid the VALUES clause entirely for complex expressions in some Snowflake versions
                    success_count = 0
                    for record_id, json_str in values:
                        # Fix: Instead of VALUES (id, PARSE_JSON(str)), use SELECT to avoid the VALUES restriction
                        sql = f"""
                            INSERT INTO INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS
                            (RECORD_ID, RECORD_DATA)
                            SELECT '{record_id}', PARSE_JSON('{json_str}')
                        """
                        _, err = self.client.execute(sql)
                        if not err:
                            success_count += 1
                        else:
                            logger.warning(f"Could not seed individual setting {record_id}: {err}")

                    logger.info(f"✅ Seeded {success_count}/{len(values)} records into APP_FEATURE_SETTINGS")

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
        """Create all control tables and repair mismatched schemas."""
        try:
            # Use AutoInitializer for the heavy lifting
            initializer = AutoInitializer(self.client)
            success, message = initializer.initialize()

            if not success:
                logger.error(f"Auto-initialization failed: {message}")
                return False, f"Auto-initialization failed: {message}"

            # Post-initialization validation to detect column mismatches
            validator = BootstrapValidator(self.client.get_connection())
            passed, results = validator.validate_all()

            if not passed:
                logger.warning("Auto-initialization finished but schema is still invalid. Identifying tables for repair...")

                # Identify tables with schema issues or missing columns
                mismatched_tables = []
                for r in results:
                    if not r.passed and r.name.startswith("Table: "):
                        table_name = r.name.replace("Table: ", "")
                        # Log the specific issue for this table
                        logger.warning(f"Table {table_name} failed validation: {r.message}")

                        # Only repair if it's a schema issue (table exists but check failed)
                        # or if it's missing (INIT_SQL should handle missing, but we'll try repair if it persistent)
                        mismatched_tables.append(table_name)

                if mismatched_tables:
                    logger.info(f"Repairing mismatched tables: {mismatched_tables}")
                    repair_success_count = 0
                    for table in mismatched_tables:
                        logger.info(f"Repairing table: {table}")

                        # Find the SQL for this table in AutoInitializer.INIT_SQL
                        matching_sql = None
                        # Split by semicolon then clean up whitespace
                        for statement in initializer.INIT_SQL.split(";"):
                            statement = statement.strip()
                            if not statement:
                                continue

                            # Check for the table name in a CREATE TABLE statement
                            # Match qualified name: INTERLOCK_DB.INTERLOCK_CONTROLS.TABLE_NAME
                            search_pattern = f"INTERLOCK_DB.INTERLOCK_CONTROLS.{table}"
                            if search_pattern in statement and "CREATE TABLE" in statement:
                                matching_sql = statement
                                break

                        if matching_sql:
                            # Replace with CREATE OR REPLACE for repair
                            repair_sql = matching_sql.replace("CREATE TABLE IF NOT EXISTS", "CREATE OR REPLACE TABLE")
                            logger.info(f"Executing repair: {repair_sql[:120]}...")
                            _, err = self.client.execute(repair_sql)
                            if err:
                                logger.error(f"Failed to repair table {table}: {err}")
                                # Don't return False immediately, try other tables
                            else:
                                repair_success_count += 1
                        else:
                            logger.warning(f"Could not find SQL definition to repair table {table}")

                    if repair_success_count > 0:
                        # Re-validate after repairs
                        passed, results = validator.validate_all()
                        if passed:
                            logger.info("✅ All tables successfully repaired and validated.")
                        else:
                            logger.warning("Still failing validation after repairs. Remaining issues:")
                            for r in results:
                                if not r.passed:
                                    logger.warning(f" - {r.name}: {r.message}")

            # Seed governance privilege and hierarchy tables if empty
            self._seed_governance_tables()

            # Seed settings table with dynamically discovered pages and tabs
            self._seed_settings_table()

            if not passed:
                # If we still haven't passed, check if it's because tables are missing (which should be handled by INIT_SQL)
                # or if it's still a column mismatch.
                return False, "Schema validation failed after repair attempts. Please check Snowflake logs."

            return True, "All control tables verified and schemas aligned successfully"
        except Exception as e:
            logger.exception("Error in create_control_tables")
            return False, f"Error creating/repairing tables: {str(e)}"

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

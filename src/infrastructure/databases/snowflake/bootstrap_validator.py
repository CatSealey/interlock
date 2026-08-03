"""Bootstrap validator for checking Snowflake control layer setup."""

from typing import Any, Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Result of a validation check."""

    name: str
    passed: bool
    message: str
    is_critical: bool = True


class BootstrapValidator:
    """Validates that Snowflake control layer is properly set up."""

    REQUIRED_TABLES = {
        "RBAC_ROLE_DEFINITIONS": ["ROLE_ID", "ROLE_NAME", "ROLE_TYPE", "ROLE_SCOPE"],
        "RBAC_ROLE_BINDINGS": ["BINDING_ID", "ROLE_ID", "USER_NAME", "IS_ACTIVE"],
        "RLS_POLICY_DEFINITIONS": ["RECORD_ID", "RECORD_DATA"],
        "RLS_ASSIGNMENTS": ["RECORD_ID", "RECORD_DATA"],
        "SOD_CONFLICT_RULES": ["RECORD_ID", "RECORD_DATA"],
        "SOD_EXCEPTIONS": ["RECORD_ID", "RECORD_DATA"],
        "GOVERNANCE_AUDIT_LOG": ["LOG_ID", "TIMESTAMP", "ACTION", "WHO"],
        "USER_PROFILES": ["RECORD_ID", "RECORD_DATA"],
        "AUTH_POLICIES": ["RECORD_ID", "RECORD_DATA"],
        "CREDENTIALS_VAULT": ["RECORD_ID", "RECORD_DATA"],
        "MONITORING_CONFIGURATION": ["RECORD_ID", "RECORD_DATA"],
        "MONITORING_METRICS": ["RECORD_ID", "RECORD_DATA"],
        "MONITORING_ALERTS": ["RECORD_ID", "RECORD_DATA"],
        "MONITORING_ANOMALIES": ["RECORD_ID", "RECORD_DATA"],
        "APP_FEATURE_SETTINGS": ["RECORD_ID", "RECORD_DATA"],
        "DB_ACCESS_HIERARCHY": ["LAYER", "ACCESS_LEVEL"],
        "DB_STANDARDIZED_ROLES": ["ROLE_ID", "LAYER", "ROLE_LEVEL"],
        "DB_STANDARDIZED_GRANTS": ["GRANT_ID", "LAYER", "CHILD_LEVEL"],
        "DB_ROLE_PERMISSIONS": ["ROLE_PERMISSION_ID", "ROLE_ID", "PRIVILEGE"],
        "DB_STANDARDIZED_AUDIT": ["AUDIT_ID", "OBJECT_TYPE", "ACTION"],
        "DB_MANAGED_DATABASES": ["DATABASE_NAME"],
        "AUTH_NETWORK_POLICIES": ["RECORD_ID", "RECORD_DATA"],
        "IP_WHITELIST_ENTRIES": ["RECORD_ID", "RECORD_DATA"],
        "DATA_ASSETS": ["RECORD_ID", "RECORD_DATA"],
        "DATA_LINEAGE": ["RECORD_ID", "RECORD_DATA"],
        "DATA_CLASSIFICATIONS": ["RECORD_ID", "RECORD_DATA"],
        "DATA_QUALITY_METRICS": ["RECORD_ID", "RECORD_DATA"],
        "HEALTH_SCAN_DEFINITIONS": ["RECORD_ID", "RECORD_DATA"],
        "HEALTH_CHECK_VIOLATIONS": ["RECORD_ID", "RECORD_DATA"],
        "INTEGRATIONS": ["RECORD_ID", "RECORD_DATA"],
        "INTEGRATION_LOGS": ["RECORD_ID", "RECORD_DATA"],
        "MIGRATION_PLANS": ["RECORD_ID", "RECORD_DATA"],
        "MIGRATION_ASSESSMENTS": ["RECORD_ID", "RECORD_DATA"],
        "GOVERNANCE_TEMPLATES": ["RECORD_ID", "RECORD_DATA"],
        "COMPLIANCE_DOCUMENTS": ["RECORD_ID", "RECORD_DATA"],
        "AUDIT_TRAIL": ["RECORD_ID", "RECORD_DATA"],
        "SCIM_ACTIVITY": ["RECORD_ID", "RECORD_DATA"],
    }

    def __init__(self, connection):
        self.conn = connection
        self.results: List[ValidationResult] = []

    def validate_all(self) -> Tuple[bool, List[ValidationResult]]:
        """Run all validation checks. Returns (all_passed, results)."""
        self.results = []

        # Check database and schema
        self._validate_database_schema()

        # Check tables
        for table_name, required_columns in self.REQUIRED_TABLES.items():
            self._validate_table(table_name, required_columns)

        all_passed = all(r.passed for r in self.results if r.is_critical)
        return all_passed, self.results

    def _validate_database_schema(self):
        """Validate INTERLOCK_DB and INTERLOCK_CONTROLS exist."""
        try:
            cursor = self.conn.cursor()

            # Check database
            cursor.execute("SHOW DATABASES LIKE 'INTERLOCK_DB'")
            if not cursor.fetchone():
                self.results.append(
                    ValidationResult(
                        name="Database",
                        passed=False,
                        message="❌ INTERLOCK_DB database does not exist",
                        is_critical=True,
                    )
                )
                return

            # Check schema
            cursor.execute("USE DATABASE INTERLOCK_DB")
            cursor.execute("SHOW SCHEMAS LIKE 'INTERLOCK_CONTROLS'")
            if not cursor.fetchone():
                self.results.append(
                    ValidationResult(
                        name="Schema",
                        passed=False,
                        message="❌ INTERLOCK_CONTROLS schema does not exist in INTERLOCK_DB",
                        is_critical=True,
                    )
                )
                return

            self.results.append(
                ValidationResult(
                    name="Database & Schema",
                    passed=True,
                    message="✅ INTERLOCK_DB.INTERLOCK_CONTROLS exists",
                    is_critical=True,
                )
            )
        except Exception as e:
            self.results.append(
                ValidationResult(
                    name="Database & Schema",
                    passed=False,
                    message=f"❌ Error checking database: {str(e)}",
                    is_critical=True,
                )
            )

    def _validate_table(self, table_name: str, required_columns: List[str]):
        """Validate that a table exists and has required columns."""
        try:
            cursor = self.conn.cursor()

            # Check table exists
            cursor.execute(
                f"SHOW TABLES LIKE '{table_name}' IN SCHEMA INTERLOCK_DB.INTERLOCK_CONTROLS"
            )
            if not cursor.fetchone():
                self.results.append(
                    ValidationResult(
                        name=f"Table: {table_name}",
                        passed=False,
                        message=f"❌ {table_name} table does not exist",
                        is_critical=True,
                    )
                )
                return

            # Check columns
            cursor.execute(f"DESCRIBE TABLE INTERLOCK_DB.INTERLOCK_CONTROLS.{table_name}")
            existing_columns = {row[0] for row in cursor.fetchall()}
            missing = set(required_columns) - existing_columns

            if missing:
                self.results.append(
                    ValidationResult(
                        name=f"Table: {table_name}",
                        passed=False,
                        message=f"❌ {table_name} missing columns: {', '.join(missing)}",
                        is_critical=True,
                    )
                )
            else:
                self.results.append(
                    ValidationResult(
                        name=f"Table: {table_name}",
                        passed=True,
                        message=f"✅ {table_name} exists with required columns",
                        is_critical=True,
                    )
                )
        except Exception as e:
            self.results.append(
                ValidationResult(
                    name=f"Table: {table_name}",
                    passed=False,
                    message=f"❌ Error checking {table_name}: {str(e)}",
                    is_critical=True,
                )
            )

    def get_failed_checks(self) -> List[ValidationResult]:
        """Get only failed validation checks."""
        return [r for r in self.results if not r.passed]

    def get_critical_failures(self) -> List[ValidationResult]:
        """Get failed critical checks."""
        return [r for r in self.results if not r.passed and r.is_critical]

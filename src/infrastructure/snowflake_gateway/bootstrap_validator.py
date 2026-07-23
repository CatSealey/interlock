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
        "RLS_POLICY_DEFINITIONS": ["POLICY_ID", "POLICY_NAME", "TABLE_NAME"],
        "SOD_CONFLICT_RULES": ["RULE_ID", "ROLE_1", "ROLE_2", "SEVERITY"],
        "SOD_EXCEPTIONS": ["EXCEPTION_ID", "USER_NAME", "ROLE_1", "ROLE_2"],
        "GOVERNANCE_AUDIT_LOG": ["LOG_ID", "TIMESTAMP", "ACTION", "WHO"],
        "USER_PROFILES": ["USER_ID", "EMAIL", "USER_TYPE", "STATUS"],
        "CREDENTIALS_VAULT": ["CREDENTIAL_ID", "CREDENTIAL_TYPE", "ENCRYPTED_VALUE"],
        "MONITORING_CONFIGURATION": ["CONFIG_ID", "SETTING_KEY", "SETTING_VALUE"],
        "APP_FEATURE_SETTINGS": ["SETTING_ID", "FEATURE_TYPE", "IS_ACTIVE"],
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
                f"SHOW TABLES IN INTERLOCK_DB.INTERLOCK_CONTROLS LIKE '{table_name}'"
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

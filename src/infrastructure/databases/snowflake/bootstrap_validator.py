"""Bootstrap validator for checking Snowflake control layer setup."""

from dataclasses import dataclass

from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.persistence.control_schema_spec import CONTROL_SCHEMA_SPEC
from src.infrastructure.persistence.schema_model import SchemaSpec


@dataclass
class ValidationResult:
    """Result of a validation check."""

    name: str
    passed: bool
    message: str
    is_critical: bool = True


class BootstrapValidator:
    """Validates that Snowflake control layer is properly set up."""

    @property
    def required_tables(self) -> dict[str, list[str]]:
        """Required columns per table, from the single schema declaration."""
        return self.schema_spec.required_columns()


    def __init__(
        self,
        connection,
        control_schema: ControlSchema | None = None,
        schema_spec: SchemaSpec | None = None,
    ):
        """Initialize the component."""
        self.conn = connection
        self.control_schema = control_schema or ControlSchema.from_env()
        self.schema_spec = schema_spec or CONTROL_SCHEMA_SPEC
        self.results: list[ValidationResult] = []

    def validate_all(self) -> tuple[bool, list[ValidationResult]]:
        """Run all validation checks. Returns (all_passed, results)."""
        self.results = []

        # Check database and schema
        self._validate_database_schema()

        # Check tables
        for table_name, required_columns in self.required_tables.items():
            self._validate_table(table_name, required_columns)

        all_passed = all(r.passed for r in self.results if r.is_critical)
        return all_passed, self.results

    def _validate_database_schema(self):
        """Validate the control database and schema exist."""
        try:
            cursor = self.conn.cursor()

            # Check database
            cursor.execute(f"SHOW DATABASES LIKE '{self.control_schema.database}'")
            if not cursor.fetchone():
                self.results.append(
                    ValidationResult(
                        name="Database",
                        passed=False,
                        message=f"❌ {self.control_schema.database} database does not exist",
                        is_critical=True,
                    )
                )
                return

            # Check schema
            cursor.execute(f"USE DATABASE {self.control_schema.database}")
            cursor.execute(f"SHOW SCHEMAS LIKE '{self.control_schema.schema}'")
            if not cursor.fetchone():
                self.results.append(
                    ValidationResult(
                        name="Schema",
                        passed=False,
                        message=(
                            f"❌ {self.control_schema.schema} schema does not exist in "
                            f"{self.control_schema.database}"
                        ),
                        is_critical=True,
                    )
                )
                return

            self.results.append(
                ValidationResult(
                    name="Database & Schema",
                    passed=True,
                    message=f"✅ {self.control_schema.qualified_schema} exists",
                    is_critical=True,
                )
            )
        except DRIVER_ERRORS as e:
            self.results.append(
                ValidationResult(
                    name="Database & Schema",
                    passed=False,
                    message=f"❌ Error checking database: {str(e)}",
                    is_critical=True,
                )
            )

    def _validate_table(self, table_name: str, required_columns: list[str]):
        """Validate that a table exists and has required columns."""
        try:
            cursor = self.conn.cursor()

            # Check table exists
            cursor.execute(
                f"SHOW TABLES LIKE '{table_name}' IN SCHEMA {self.control_schema.qualified_schema}"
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
            cursor.execute(f"DESCRIBE TABLE {self.control_schema.table(table_name)}")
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
        except DRIVER_ERRORS as e:
            self.results.append(
                ValidationResult(
                    name=f"Table: {table_name}",
                    passed=False,
                    message=f"❌ Error checking {table_name}: {str(e)}",
                    is_critical=True,
                )
            )

    def get_failed_checks(self) -> list[ValidationResult]:
        """Get only failed validation checks."""
        return [r for r in self.results if not r.passed]

    def get_critical_failures(self) -> list[ValidationResult]:
        """Get failed critical checks."""
        return [r for r in self.results if not r.passed and r.is_critical]

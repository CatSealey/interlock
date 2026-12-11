"""Declaration of the InterLock control-layer schema.

Single source of truth for control tables. Drives creation, repair, and
validation, and is rendered to provider-specific DDL by each SQL dialect.

Generated from the original AutoInitializer.INIT_SQL and verified against it.
"""

from __future__ import annotations

from src.infrastructure.persistence.schema_model import (
    ColumnSpec,
    ColumnType,
    ForeignKeySpec,
    SchemaSpec,
    SqlDefault,
    TableSpec,
)

CONTROL_SCHEMA_SPEC = SchemaSpec(
    tables=(
        TableSpec(
            name="RBAC_ROLE_DEFINITIONS",
            columns=(
                ColumnSpec("ROLE_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("ROLE_NAME", ColumnType.STRING, nullable=False, unique=True),
                ColumnSpec("ROLE_TYPE", ColumnType.STRING, nullable=False),
                ColumnSpec("ROLE_SCOPE", ColumnType.STRING, nullable=False),
                ColumnSpec("PARENT_ROLE", ColumnType.STRING),
                ColumnSpec("BUSINESS_OWNER", ColumnType.STRING),
                ColumnSpec("BUSINESS_JUSTIFICATION", ColumnType.STRING),
                ColumnSpec("REVIEW_FREQUENCY_DAYS", ColumnType.INTEGER),
                ColumnSpec("IS_ENABLED", ColumnType.BOOLEAN, default=True),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("ROLE_ID", "ROLE_NAME", "ROLE_TYPE", "ROLE_SCOPE",),
        ),
        TableSpec(
            name="RBAC_ROLE_BINDINGS",
            columns=(
                ColumnSpec("BINDING_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("ROLE_ID", ColumnType.STRING, nullable=False),
                ColumnSpec("USER_NAME", ColumnType.STRING, nullable=False),
                ColumnSpec("BINDING_REASON", ColumnType.STRING),
                ColumnSpec(
                    "BINDING_DATE", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec("EXPIRATION_DATE", ColumnType.TIMESTAMP),
                ColumnSpec("IS_ACTIVE", ColumnType.BOOLEAN, default=True),
            ),
            required_columns=("BINDING_ID", "ROLE_ID", "USER_NAME", "IS_ACTIVE",),
            foreign_keys=(ForeignKeySpec("ROLE_ID", "RBAC_ROLE_DEFINITIONS", "ROLE_ID"),),
        ),
        TableSpec(
            name="RLS_POLICY_DEFINITIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="RLS_ASSIGNMENTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="CLS_POLICIES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="TAG_BINDINGS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="POLICY_REVIEWS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="SECURITY_AUDIT_LOG",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="SOD_CONFLICT_RULES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="SOD_EXCEPTIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="GOVERNANCE_AUDIT_LOG",
            columns=(
                ColumnSpec("LOG_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("TIMESTAMP", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec("ACTION", ColumnType.STRING, nullable=False),
                ColumnSpec("WHO", ColumnType.STRING, nullable=False),
                ColumnSpec("WHAT", ColumnType.STRING, nullable=False),
                ColumnSpec("BEFORE_STATE", ColumnType.STRING),
                ColumnSpec("AFTER_STATE", ColumnType.STRING),
                ColumnSpec("STATUS", ColumnType.STRING, default="SUCCESS"),
                ColumnSpec("ERROR_MESSAGE", ColumnType.STRING),
            ),
            required_columns=("LOG_ID", "TIMESTAMP", "ACTION", "WHO",),
        ),
        TableSpec(
            name="USER_PROFILES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="CREDENTIALS_VAULT",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_CONFIG",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="DB_ACCESS_HIERARCHY",
            columns=(
                ColumnSpec("LAYER", ColumnType.STRING, nullable=False),
                ColumnSpec("ACCESS_LEVEL", ColumnType.STRING, nullable=False),
                ColumnSpec("PARENT_LAYER", ColumnType.STRING, nullable=False),
                ColumnSpec("PARENT_ACCESS_LEVEL", ColumnType.STRING),
            ),
            required_columns=("LAYER", "ACCESS_LEVEL",),
        ),
        TableSpec(
            name="DB_STANDARDIZED_ROLES",
            columns=(
                ColumnSpec("ROLE_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("LAYER", ColumnType.STRING, nullable=False),
                ColumnSpec("ROLE_LEVEL", ColumnType.STRING, nullable=False),
                ColumnSpec("DESCRIPTION", ColumnType.STRING),
                ColumnSpec("IS_ACTIVE", ColumnType.BOOLEAN, default=True),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("ROLE_ID", "LAYER", "ROLE_LEVEL",),
        ),
        TableSpec(
            name="DB_STANDARDIZED_GRANTS",
            columns=(
                ColumnSpec("GRANT_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("LAYER", ColumnType.STRING, nullable=False),
                ColumnSpec("CHILD_LEVEL", ColumnType.STRING, nullable=False),
                ColumnSpec("PARENT_LEVEL", ColumnType.STRING, nullable=False),
                ColumnSpec("DESCRIPTION", ColumnType.STRING),
                ColumnSpec("IS_ACTIVE", ColumnType.BOOLEAN, default=True),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("GRANT_ID", "LAYER", "CHILD_LEVEL",),
        ),
        TableSpec(
            name="DB_ROLE_PERMISSIONS",
            columns=(
                ColumnSpec("ROLE_PERMISSION_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("ROLE_ID", ColumnType.STRING, nullable=False),
                ColumnSpec("PRIVILEGE", ColumnType.STRING, nullable=False),
                ColumnSpec("CHILD_OBJECT_TYPE", ColumnType.STRING),
                ColumnSpec("PRIVILEGE_TYPE", ColumnType.STRING, default="GRANT"),
                ColumnSpec("IS_ACTIVE", ColumnType.BOOLEAN, default=True),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("ROLE_PERMISSION_ID", "ROLE_ID", "PRIVILEGE",),
        ),
        TableSpec(
            name="DB_STANDARDIZED_ACCOUNT_ROLE_MAPPING",
            columns=(
                ColumnSpec("MAPPING_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("ROLE_ID", ColumnType.STRING, nullable=False),
                ColumnSpec("ACCOUNT_ROLE_NAME", ColumnType.STRING, nullable=False),
                ColumnSpec("IS_ACTIVE", ColumnType.BOOLEAN, default=True),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("MAPPING_ID", "ROLE_ID", "ACCOUNT_ROLE_NAME",),
        ),
        TableSpec(
            name="DB_STANDARDIZED_AUDIT",
            columns=(
                ColumnSpec("AUDIT_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("OBJECT_TYPE", ColumnType.STRING, nullable=False),
                ColumnSpec("OBJECT_ID", ColumnType.STRING, nullable=False),
                ColumnSpec("ACTION", ColumnType.STRING, nullable=False),
                ColumnSpec("CHANGED_BY", ColumnType.STRING),
                ColumnSpec(
                    "CHANGED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec("REASON", ColumnType.STRING),
            ),
            required_columns=("AUDIT_ID", "OBJECT_TYPE", "ACTION",),
        ),
        TableSpec(
            name="AUTH_NETWORK_POLICIES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="IP_WHITELIST_ENTRIES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="DATA_ASSETS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="DATA_LINEAGE",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="DATA_CLASSIFICATIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="DATA_QUALITY_METRICS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="HEALTH_SCAN_DEFINITIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="HEALTH_CHECK_VIOLATIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="INTEGRATIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="INTEGRATION_LOGS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MIGRATION_PLANS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MIGRATION_ASSESSMENTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_RBAC_DRIFT_FINDINGS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_TASK_EXECUTIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_ALERT_EXECUTIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_INGESTION_PIPES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_TRUST_CENTER_FINDINGS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_ACCESS_HISTORY_EVENTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_LOGIN_ANOMALIES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_NOTIFICATION_CHANNELS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MONITORING_NOTIFICATION_DELIVERY_ATTEMPTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="GOVERNANCE_TEMPLATES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="COMPLIANCE_DOCUMENTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="AUDIT_TRAIL",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="AUTH_POLICIES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="MANAGED_DATABASES",
            columns=(
                ColumnSpec("DATABASE_NAME", ColumnType.STRING, primary_key=True, nullable=False),
            ),
            required_columns=("DATABASE_NAME",),
        ),
        # SENSITIVE_OBJECTS - objects/columns flagged sensitive for Access
        # History / exfiltration monitoring and RBAC's sensitive-object
        # access reporting.
        TableSpec(
            name="SENSITIVE_OBJECTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("DATABASE_NAME", ColumnType.STRING, nullable=False),
                ColumnSpec("SCHEMA_NAME", ColumnType.STRING, nullable=False),
                ColumnSpec("OBJECT_NAME", ColumnType.STRING),
                ColumnSpec("COLUMN_NAME", ColumnType.STRING),
                ColumnSpec("OBJECT_TYPE", ColumnType.STRING, default="TABLE"),
                ColumnSpec("SENSITIVITY", ColumnType.STRING),
                ColumnSpec("REASON", ColumnType.STRING),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "DATABASE_NAME", "SCHEMA_NAME",),
        ),
        # APP_FEATURE_SETTINGS - Manage page and tab visibility

        TableSpec(
            name="APP_FEATURE_SETTINGS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # SCIM_ACTIVITY - Track identity sync events

        TableSpec(
            name="SCIM_ACTIVITY",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # PARTNER_ACCESS - Third-party access grants with sponsor and perimeter metadata

        TableSpec(
            name="PARTNER_ACCESS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # USER_CREDENTIALS - Tracked PATs, key-pairs and passwords

        TableSpec(
            name="USER_CREDENTIALS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # PROVISIONING_REQUESTS - Staged identity provisioning awaiting approval

        TableSpec(
            name="PROVISIONING_REQUESTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # SOD_EXCEPTION_REQUESTS - Dual-approval break-glass exceptions

        TableSpec(
            name="SOD_EXCEPTION_REQUESTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # RBAC_MUTATION_REQUESTS - Staged privilege changes awaiting approval
        TableSpec(
            name="RBAC_MUTATION_REQUESTS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # OFFBOARDING_CASES - Staged offboarding lifecycle state

        TableSpec(
            name="OFFBOARDING_CASES",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # KEY_ROTATIONS - Zero-downtime dual key-pair rotation state

        TableSpec(
            name="KEY_ROTATIONS",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        # SERVICE_ACCOUNT_REGISTRY - Application owners for non-human identities

        TableSpec(
            name="SERVICE_ACCOUNT_REGISTRY",
            columns=(
                ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RECORD_ID", "RECORD_DATA",),
        ),
        TableSpec(
            name="GUARDRAIL_RULES",
            columns=(
                ColumnSpec("RULE_ID", ColumnType.STRING, primary_key=True),
                ColumnSpec("NAME", ColumnType.STRING, nullable=False),
                ColumnSpec("DESCRIPTION", ColumnType.STRING),
                ColumnSpec("RULE_TYPE", ColumnType.STRING, nullable=False),
                ColumnSpec("ENABLED", ColumnType.BOOLEAN, default=True),
                ColumnSpec("CONDITION", ColumnType.STRING),
                ColumnSpec("ACTION", ColumnType.STRING, nullable=False),
                ColumnSpec("SEVERITY", ColumnType.STRING, nullable=False),
                ColumnSpec("TAGS", ColumnType.STRING),
                ColumnSpec("CREATED_BY", ColumnType.STRING),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("RULE_ID", "NAME", "RULE_TYPE", "ACTION", "SEVERITY"),
        ),
        TableSpec(
            name="AUTO_REVOKE_CONFIG",
            columns=(
                ColumnSpec("ENABLED", ColumnType.BOOLEAN, default=True),
                ColumnSpec("GRACE_PERIOD_DAYS", ColumnType.STRING),
                ColumnSpec("CHECK_FREQUENCY_HOURS", ColumnType.STRING),
                ColumnSpec("AUTO_REVOKE_ON_EXPIRATION", ColumnType.BOOLEAN, default=True),
                ColumnSpec("NOTIFY_BEFORE_HOURS", ColumnType.STRING),
                ColumnSpec("REQUIRE_APPROVAL", ColumnType.BOOLEAN, default=False),
                ColumnSpec(
                    "CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
                ColumnSpec(
                    "UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
            ),
            required_columns=("ENABLED",),
        ),
    ),
)

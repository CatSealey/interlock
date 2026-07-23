"""
Auto-initialization system for InterLock

Automatically detects and creates missing database objects on app startup.
This eliminates manual setup for new clients.
"""

import logging
from typing import Any, Tuple, List
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient
from src.infrastructure.snowflake_gateway.bootstrap_validator import BootstrapValidator


logger = logging.getLogger(__name__)


class AutoInitializer:
    """Automatically initialize Snowflake infrastructure on app startup."""

    # SQL to create all database objects
    INIT_SQL = """
    -- Create database
    CREATE DATABASE IF NOT EXISTS INTERLOCK_DB;

    -- Create schema
    CREATE SCHEMA IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS;

    -- RBAC_ROLE_DEFINITIONS
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_DEFINITIONS (
        ROLE_ID VARCHAR PRIMARY KEY,
        ROLE_NAME VARCHAR NOT NULL UNIQUE,
        ROLE_TYPE VARCHAR NOT NULL,
        ROLE_SCOPE VARCHAR NOT NULL,
        PARENT_ROLE VARCHAR,
        BUSINESS_OWNER VARCHAR,
        IS_ENABLED BOOLEAN DEFAULT TRUE,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- RBAC_ROLE_BINDINGS
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_BINDINGS (
        BINDING_ID VARCHAR PRIMARY KEY,
        ROLE_ID VARCHAR NOT NULL,
        USER_NAME VARCHAR NOT NULL,
        BINDING_REASON VARCHAR,
        BINDING_DATE TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        EXPIRATION_DATE TIMESTAMP,
        IS_ACTIVE BOOLEAN DEFAULT TRUE,
        FOREIGN KEY (ROLE_ID) REFERENCES INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_DEFINITIONS(ROLE_ID)
    );

    -- RLS_POLICY_DEFINITIONS
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.RLS_POLICY_DEFINITIONS (
        POLICY_ID VARCHAR PRIMARY KEY,
        POLICY_NAME VARCHAR NOT NULL,
        DATABASE_NAME VARCHAR NOT NULL,
        SCHEMA_NAME VARCHAR NOT NULL,
        TABLE_NAME VARCHAR NOT NULL,
        FILTER_COLUMN VARCHAR NOT NULL,
        FILTER_EXPRESSION VARCHAR NOT NULL,
        IS_ENABLED BOOLEAN DEFAULT TRUE,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- SOD_CONFLICT_RULES
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.SOD_CONFLICT_RULES (
        RULE_ID VARCHAR PRIMARY KEY,
        ROLE_1 VARCHAR NOT NULL,
        ROLE_2 VARCHAR NOT NULL,
        SEVERITY VARCHAR NOT NULL,
        DESCRIPTION VARCHAR,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- SOD_EXCEPTIONS
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.SOD_EXCEPTIONS (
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
    );

    -- GOVERNANCE_AUDIT_LOG
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.GOVERNANCE_AUDIT_LOG (
        LOG_ID VARCHAR PRIMARY KEY,
        TIMESTAMP TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ACTION VARCHAR NOT NULL,
        WHO VARCHAR NOT NULL,
        WHAT VARCHAR NOT NULL,
        BEFORE_STATE VARCHAR,
        AFTER_STATE VARCHAR,
        STATUS VARCHAR DEFAULT 'SUCCESS',
        ERROR_MESSAGE VARCHAR
    );

    -- USER_PROFILES
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.USER_PROFILES (
        USER_ID VARCHAR PRIMARY KEY,
        EMAIL VARCHAR NOT NULL UNIQUE,
        USER_TYPE VARCHAR NOT NULL,
        STATUS VARCHAR DEFAULT 'ACTIVE',
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- CREDENTIALS_VAULT
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.CREDENTIALS_VAULT (
        CREDENTIAL_ID VARCHAR PRIMARY KEY,
        CREDENTIAL_TYPE VARCHAR NOT NULL,
        CREDENTIAL_NAME VARCHAR NOT NULL,
        ENCRYPTED_VALUE VARCHAR NOT NULL,
        EXPIRATION_DATE TIMESTAMP,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        ROTATED_AT TIMESTAMP
    );

    -- MONITORING_CONFIGURATION
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.MONITORING_CONFIGURATION (
        CONFIG_ID VARCHAR PRIMARY KEY,
        SETTING_KEY VARCHAR NOT NULL,
        SETTING_VALUE VARCHAR NOT NULL,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- DB_ACCESS_HIERARCHY
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.DB_ACCESS_HIERARCHY (
        LAYER STRING NOT NULL,
        ACCESS_LEVEL STRING NOT NULL,
        PARENT_LAYER STRING NOT NULL,
        PARENT_ACCESS_LEVEL STRING
    );

    -- DB_STANDARDIZED_ROLES
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_ROLES (
        ROLE_ID STRING PRIMARY KEY,
        LAYER STRING NOT NULL,
        ROLE_LEVEL STRING NOT NULL,
        DESCRIPTION STRING,
        IS_ACTIVE BOOLEAN DEFAULT TRUE,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
    );

    -- DB_STANDARDIZED_GRANTS
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_GRANTS (
        GRANT_ID STRING PRIMARY KEY,
        LAYER STRING NOT NULL,
        CHILD_LEVEL STRING NOT NULL,
        PARENT_LEVEL STRING NOT NULL,
        DESCRIPTION STRING,
        IS_ACTIVE BOOLEAN DEFAULT TRUE,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
    );

    -- DB_ROLE_PERMISSIONS
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.DB_ROLE_PERMISSIONS (
        ROLE_PERMISSION_ID STRING PRIMARY KEY,
        ROLE_ID STRING NOT NULL,
        PRIVILEGE STRING NOT NULL,
        CHILD_OBJECT_TYPE STRING,
        PRIVILEGE_TYPE STRING DEFAULT 'GRANT',
        IS_ACTIVE BOOLEAN DEFAULT TRUE,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
    );

    -- DB_STANDARDIZED_AUDIT
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.DB_STANDARDIZED_AUDIT (
        AUDIT_ID STRING PRIMARY KEY,
        OBJECT_TYPE STRING NOT NULL,
        OBJECT_ID STRING NOT NULL,
        ACTION STRING NOT NULL,
        CHANGED_BY STRING,
        CHANGED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
        REASON STRING
    );

    -- DB_MANAGED_DATABASES
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.DB_MANAGED_DATABASES (
        DATABASE_NAME STRING NOT NULL PRIMARY KEY
    );

    -- APP_FEATURE_SETTINGS - Manage page and tab visibility
    CREATE TABLE IF NOT EXISTS INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS (
        SETTING_ID VARCHAR PRIMARY KEY,
        FEATURE_TYPE VARCHAR NOT NULL,
        PAGE_ID VARCHAR,
        TAB_NAME VARCHAR,
        IS_ACTIVE BOOLEAN DEFAULT TRUE,
        CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Create indexes
    CREATE INDEX IF NOT EXISTS IX_RBAC_BINDINGS_ROLE
        ON INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_BINDINGS(ROLE_ID);

    CREATE INDEX IF NOT EXISTS IX_RBAC_BINDINGS_USER
        ON INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_BINDINGS(USER_NAME, IS_ACTIVE);

    CREATE INDEX IF NOT EXISTS IX_AUDIT_LOG_TIMESTAMP
        ON INTERLOCK_DB.INTERLOCK_CONTROLS.GOVERNANCE_AUDIT_LOG(TIMESTAMP);

    CREATE INDEX IF NOT EXISTS IX_AUDIT_LOG_ACTION
        ON INTERLOCK_DB.INTERLOCK_CONTROLS.GOVERNANCE_AUDIT_LOG(ACTION, WHO);

    CREATE INDEX IF NOT EXISTS IX_SOD_EXCEPTIONS_USER
        ON INTERLOCK_DB.INTERLOCK_CONTROLS.SOD_EXCEPTIONS(USER_NAME, STATUS);
    """

    def __init__(self, client: SnowflakeClient):
        self.client = client

    def initialize(self) -> Tuple[bool, str]:
        """
        Auto-initialize the database if needed.

        Returns:
            (success: bool, message: str)
        """
        # Check if already initialized
        validator = BootstrapValidator(self.client.get_connection())
        passed, results = validator.validate_all()

        if passed:
            logger.info("✅ InterLock is already initialized")
            return True, "Already initialized"

        logger.info("🔄 Auto-initializing InterLock database objects...")

        try:
            # Execute all initialization SQL
            for statement in self.INIT_SQL.split(";"):
                statement = statement.strip()
                if statement and not statement.startswith("--"):
                    cursor, error = self.client.execute(statement)
                    if error:
                        logger.error(f"Failed to execute: {statement[:50]}... Error: {error}")
                        return False, f"Initialization failed: {error}"

            logger.info("✅ InterLock initialization complete")
            return True, "Initialized successfully"

        except Exception as e:
            logger.error(f"❌ Initialization error: {str(e)}")
            return False, f"Initialization failed: {str(e)}"

    def get_status(self) -> dict:
        """Get detailed initialization status."""
        if not self.client.is_configured():
            return {
                "status": "NOT_CONFIGURED",
                "message": "Snowflake credentials not configured",
                "details": self.client.get_missing_credentials(),
            }

        if not self.client.get_connection():
            return {
                "status": "DISCONNECTED",
                "message": "Cannot connect to Snowflake",
                "details": self.client.get_error(),
            }

        try:
            validator = BootstrapValidator(self.client.get_connection())
            passed, results = validator.validate_all()

            return {
                "status": "INITIALIZED" if passed else "INCOMPLETE",
                "message": "All checks passed" if passed else "Some checks failed",
                "details": [
                    {
                        "name": r.name,
                        "passed": r.passed,
                        "message": r.message,
                    }
                    for r in results
                ],
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "message": f"Error checking status: {str(e)}",
                "details": str(e),
            }

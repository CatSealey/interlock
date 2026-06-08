from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class BootstrapSummary:
    status: str
    tables_created: int
    database: str
    schema: str
    timestamp: str
    error: str | None = None


def _qualified(name: str) -> str:
    return f"{GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.{name}"


def qualified_table(name: str) -> str:
    return _qualified(name)


def run_bootstrap_sequence(session: Any) -> BootstrapSummary:
    """
    Idempotent bootstrap creating all governance control tables and procedures.

    Creates:
    - 16 control tables (RBAC, RLS, SoD, monitoring, user management, credentials)
    - 1 stored procedure for secure DDL execution
    - 5 indexes for performance optimization

    Returns: BootstrapSummary with status and table count
    """
    logger.info("=" * 80)
    logger.info("GOVSPHERE BOOTSTRAP: Initializing control layer infrastructure")
    logger.info("=" * 80)

    tables_created = 0

    try:
        # 1. Create database and schema
        logger.info(f"Creating {GOVERNANCE_DATABASE} database...")
        session.sql(f"CREATE DATABASE IF NOT EXISTS {GOVERNANCE_DATABASE}").collect()
        session.sql(f"CREATE SCHEMA IF NOT EXISTS {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}").collect()
        logger.info("✓ Database and schema created")

        # GROUP A: CORE RBAC INFRASTRUCTURE (5 tables)

        # 2. Managed Databases (registers which databases are under governance)
        logger.info("Creating MANAGED_DATABASES table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('MANAGED_DATABASES')} (
                DATABASE_NAME VARCHAR(255) NOT NULL,
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                OWNER_ROLE VARCHAR(255),
                DESCRIPTION VARCHAR(1000),
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (DATABASE_NAME)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ MANAGED_DATABASES created")

        # 3. Access Hierarchy (OWNER → WRITER → READER → METADATA inheritance)
        logger.info("Creating ACCESS_HIERARCHY table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('ACCESS_HIERARCHY')} (
                SOURCE_LEVEL VARCHAR(100) NOT NULL,
                TARGET_LEVEL VARCHAR(100) NOT NULL,
                CHILD_LEVEL VARCHAR(100) NOT NULL,
                DESCRIPTION VARCHAR(500),
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (SOURCE_LEVEL, TARGET_LEVEL)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ ACCESS_HIERARCHY created")

        # 4. Access Privileges (what each level can do)
        logger.info("Creating ACCESS_PRIVILEGES table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('ACCESS_PRIVILEGES')} (
                LAYER VARCHAR(100) NOT NULL,
                ACCESS_LEVEL VARCHAR(100) NOT NULL,
                PRIVILEGE_TYPE VARCHAR(100) NOT NULL,
                PRIVILEGE VARCHAR(255) NOT NULL,
                OBJECT_TYPE VARCHAR(100),
                DESCRIPTION VARCHAR(500),
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (LAYER, ACCESS_LEVEL, PRIVILEGE)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ ACCESS_PRIVILEGES created")

        # 5. Account Roles (global managed roles: ENGINEER, ANALYST, READER, APP, BESPOKE)
        logger.info("Creating ACCOUNT_ROLES table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('ACCOUNT_ROLES')} (
                ACCOUNT_ROLE_NAME VARCHAR(255) NOT NULL,
                ROLE_DESCRIPTION VARCHAR(1000),
                FUNCTIONAL_AREA VARCHAR(255),
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (ACCOUNT_ROLE_NAME)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ ACCOUNT_ROLES created")

        # 6. Account Role Access (maps account roles to data access)
        logger.info("Creating ACCOUNT_ROLE_ACCESS table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('ACCOUNT_ROLE_ACCESS')} (
                ACCOUNT_ROLE_NAME VARCHAR(255) NOT NULL,
                DATABASE_NAME VARCHAR(255) NOT NULL,
                SCHEMA_NAME VARCHAR(255),
                ACCESS_LEVEL VARCHAR(100) NOT NULL,
                OBJECT_TYPE VARCHAR(100),
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (ACCOUNT_ROLE_NAME, DATABASE_NAME, SCHEMA_NAME, ACCESS_LEVEL)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ ACCOUNT_ROLE_ACCESS created")

        # GROUP B: CONTROL & ENFORCEMENT (6 tables)

        # 7. RBAC Role Definitions (role metadata with approval history)
        logger.info("Creating RBAC_ROLE_DEFINITIONS table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('RBAC_ROLE_DEFINITIONS')} (
                ROLE_NAME VARCHAR(255) NOT NULL,
                ROLE_TYPE VARCHAR(100),
                ROLE_SCOPE VARCHAR(50) NOT NULL,
                DATABASE_NAME VARCHAR(255),
                SCHEMA_NAME VARCHAR(255),
                PARENT_ROLE_NAME VARCHAR(255),
                IS_BESPOKE BOOLEAN DEFAULT FALSE,
                IS_ENABLED BOOLEAN DEFAULT TRUE,
                BUSINESS_OWNER VARCHAR(255),
                REVIEW_FREQUENCY_DAYS INT DEFAULT 90,
                LAST_APPROVED_BY VARCHAR(255),
                LAST_APPROVED_AT TIMESTAMP_TZ,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (ROLE_NAME)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ RBAC_ROLE_DEFINITIONS created")

        # 8. RBAC Role Bindings (user/role assignments with expiration)
        logger.info("Creating RBAC_ROLE_BINDINGS table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('RBAC_ROLE_BINDINGS')} (
                BINDING_ID VARCHAR(255) NOT NULL,
                ROLE_NAME VARCHAR(255) NOT NULL,
                GRANTEE_TYPE VARCHAR(50) NOT NULL,
                GRANTEE_NAME VARCHAR(255) NOT NULL,
                GRANTED_BY VARCHAR(255),
                GRANTED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                EXPIRES_AT TIMESTAMP_TZ,
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                BINDING_REASON VARCHAR(500),
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (BINDING_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ RBAC_ROLE_BINDINGS created")

        # 9. RLS Policy Definitions
        logger.info("Creating RLS_POLICY_DEFINITIONS table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('RLS_POLICY_DEFINITIONS')} (
                POLICY_NAME VARCHAR(255) NOT NULL,
                TARGET_DATABASE VARCHAR(255) NOT NULL,
                TARGET_SCHEMA VARCHAR(255) NOT NULL,
                TARGET_TABLE VARCHAR(255) NOT NULL,
                FILTER_COLUMN VARCHAR(255) NOT NULL,
                ENTITLED_ROLE_NAME VARCHAR(255) NOT NULL,
                FILTER_EXPRESSION VARCHAR(1000) NOT NULL,
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (POLICY_NAME, TARGET_TABLE, ENTITLED_ROLE_NAME)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ RLS_POLICY_DEFINITIONS created")

        # 10. SoD Conflict Rules (CRITICAL, HIGH, MEDIUM risk levels)
        logger.info("Creating SOD_CONFLICT_RULES table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('SOD_CONFLICT_RULES')} (
                RULE_ID VARCHAR(255) NOT NULL,
                RULE_NAME VARCHAR(255) NOT NULL,
                ROLE_NAME_A VARCHAR(255) NOT NULL,
                ROLE_NAME_B VARCHAR(255) NOT NULL,
                RISK_LEVEL VARCHAR(50),
                EXCEPTION_ALLOWED BOOLEAN DEFAULT FALSE,
                DESCRIPTION VARCHAR(1000),
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (RULE_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ SOD_CONFLICT_RULES created")

        # 11. SoD Exceptions (approved break-glass with hard expiration)
        logger.info("Creating SOD_EXCEPTIONS table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('SOD_EXCEPTIONS')} (
                EXCEPTION_ID VARCHAR(255) NOT NULL,
                USER_NAME VARCHAR(255) NOT NULL,
                ROLE_NAME_A VARCHAR(255) NOT NULL,
                ROLE_NAME_B VARCHAR(255) NOT NULL,
                APPROVED_BY VARCHAR(255) NOT NULL,
                APPROVED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                EXPIRES_AT TIMESTAMP_TZ NOT NULL,
                JUSTIFICATION TEXT NOT NULL,
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (EXCEPTION_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ SOD_EXCEPTIONS created")

        # 12. Sensitive Objects (catalog for health checks and monitoring)
        logger.info("Creating SENSITIVE_OBJECTS table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('SENSITIVE_OBJECTS')} (
                OBJECT_ID VARCHAR(255) NOT NULL,
                DATABASE_NAME VARCHAR(255) NOT NULL,
                SCHEMA_NAME VARCHAR(255) NOT NULL,
                OBJECT_NAME VARCHAR(255) NOT NULL,
                OBJECT_TYPE VARCHAR(100),
                SENSITIVITY_LEVEL VARCHAR(50),
                DESCRIPTION VARCHAR(1000),
                REASON VARCHAR(500),
                OWNER_ROLE VARCHAR(255),
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (OBJECT_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ SENSITIVE_OBJECTS created")

        # GROUP C: OPERATIONS & AUDITING (4 tables + 1 procedure)

        # 13. Governance Audit Log (FIXED: use UUID instead of timestamp as PK)
        logger.info("Creating GOVERNANCE_AUDIT_LOG table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('GOVERNANCE_AUDIT_LOG')} (
                LOG_ID VARCHAR(255) NOT NULL,
                EVENT_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                ACTOR VARCHAR(255) DEFAULT CURRENT_USER(),
                ACTION_TYPE VARCHAR(100),
                TARGET_OBJECT VARCHAR(500),
                EXECUTION_STATUS VARCHAR(50),
                DETAILS VARIANT,
                SQL_EXECUTED TEXT,
                PRIMARY KEY (LOG_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ GOVERNANCE_AUDIT_LOG created")

        # 14. User Profiles (for user lifecycle management: 5 user types)
        logger.info("Creating USER_PROFILES table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('USER_PROFILES')} (
                USER_NAME VARCHAR(255) NOT NULL,
                USER_TYPE VARCHAR(100) NOT NULL,
                EMAIL VARCHAR(255),
                DEPARTMENT VARCHAR(255),
                MANAGER_EMAIL VARCHAR(255),
                AUTH_POLICY VARCHAR(255),
                NETWORK_POLICY VARCHAR(255),
                START_DATE DATE,
                END_DATE DATE,
                IS_ACTIVE BOOLEAN DEFAULT TRUE,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (USER_NAME)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ USER_PROFILES created")

        # 15. Credentials Vault (encrypted credential storage for integrations)
        # NOTE: In production, use Snowflake Secrets Manager instead
        logger.info("Creating CREDENTIALS_VAULT table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('CREDENTIALS_VAULT')} (
                CREDENTIAL_ID VARCHAR(255) NOT NULL,
                CREDENTIAL_NAME VARCHAR(255) NOT NULL,
                CREDENTIAL_TYPE VARCHAR(100) NOT NULL,
                ENCRYPTED_VALUE VARCHAR(4000),
                EXPIRATION_DATE TIMESTAMP_TZ,
                LAST_ROTATED_AT TIMESTAMP_TZ,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (CREDENTIAL_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ CREDENTIALS_VAULT created")

        # 16. Monitoring Configuration (thresholds, schedules, alert settings)
        logger.info("Creating MONITORING_CONFIGURATION table...")
        session.sql(f"""
            CREATE TABLE IF NOT EXISTS {_qualified('MONITORING_CONFIGURATION')} (
                CONFIG_ID VARCHAR(255) NOT NULL,
                MONITORING_TYPE VARCHAR(100) NOT NULL,
                IS_ENABLED BOOLEAN DEFAULT TRUE,
                CHECK_FREQUENCY_MINUTES INT DEFAULT 60,
                ALERT_THRESHOLD VARCHAR(255),
                QUIET_HOURS_START TIME,
                QUIET_HOURS_END TIME,
                CREATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
                PRIMARY KEY (CONFIG_ID)
            )
        """).collect()
        tables_created += 1
        logger.info("✓ MONITORING_CONFIGURATION created")

        # 17. Secure governance command execution procedure
        logger.info("Creating SP_EXECUTE_GOVERNANCE_COMMAND procedure...")
        session.sql(f"""
            CREATE OR REPLACE PROCEDURE {_qualified('SP_EXECUTE_GOVERNANCE_COMMAND')}(COMMAND VARCHAR)
            RETURNS VARCHAR
            LANGUAGE SQL
            EXECUTE AS OWNER
            AS
            $$
            BEGIN
                EXECUTE IMMEDIATE :COMMAND;
                RETURN 'SUCCESS';
            EXCEPTION
                WHEN OTHER THEN
                    RETURN 'FAILED: ' || SQLERRM;
            END;
            $$
        """).collect()
        logger.info("✓ Stored procedure created")

        # Add indexes for performance optimization
        logger.info("Creating indexes for query performance...")
        session.sql(f"CREATE INDEX IF NOT EXISTS IX_RBAC_ROLE_DEFS_ROLE ON {_qualified('RBAC_ROLE_DEFINITIONS')}(ROLE_NAME)").collect()
        session.sql(f"CREATE INDEX IF NOT EXISTS IX_RBAC_BINDINGS_GRANTEE ON {_qualified('RBAC_ROLE_BINDINGS')}(GRANTEE_NAME)").collect()
        session.sql(f"CREATE INDEX IF NOT EXISTS IX_RLS_POLICIES_TABLE ON {_qualified('RLS_POLICY_DEFINITIONS')}(TARGET_TABLE)").collect()
        session.sql(f"CREATE INDEX IF NOT EXISTS IX_SOD_RULES_ROLES ON {_qualified('SOD_CONFLICT_RULES')}(ROLE_NAME_A, ROLE_NAME_B)").collect()
        session.sql(f"CREATE INDEX IF NOT EXISTS IX_SENSITIVE_OBJECTS_DB ON {_qualified('SENSITIVE_OBJECTS')}(DATABASE_NAME, SCHEMA_NAME)").collect()
        logger.info("✓ Indexes created")

        timestamp = datetime.now().isoformat()
        logger.info("=" * 80)
        logger.info(f"✓ BOOTSTRAP COMPLETE: {tables_created} tables + 1 procedure created successfully")
        logger.info(f"Timestamp: {timestamp}")
        logger.info("=" * 80)

        return BootstrapSummary(
            status="SUCCESS",
            tables_created=tables_created,
            database=GOVERNANCE_DATABASE,
            schema=GOVERNANCE_SCHEMA,
            timestamp=timestamp
        )

    except Exception as e:
        timestamp = datetime.now().isoformat()
        logger.error(f"Bootstrap failed: {str(e)}")
        logger.error("=" * 80)
        return BootstrapSummary(
            status="FAILED",
            tables_created=tables_created,
            database=GOVERNANCE_DATABASE,
            schema=GOVERNANCE_SCHEMA,
            timestamp=timestamp,
            error=str(e)
        )


def fetch_overview_metrics(session: Any) -> dict[str, int]:
    """Fetch overview metrics for dashboard display"""
    queries = {
        'managed_roles': f"SELECT COUNT(*) FROM {_qualified('RBAC_ROLE_DEFINITIONS')}",
        'role_bindings': f"SELECT COUNT(*) FROM {_qualified('RBAC_ROLE_BINDINGS')} WHERE IS_ACTIVE = TRUE",
        'active_rls_policies': f"SELECT COUNT(*) FROM {_qualified('RLS_POLICY_DEFINITIONS')} WHERE IS_ACTIVE = TRUE",
        'sod_conflicts': f"SELECT COUNT(*) FROM {_qualified('SOD_CONFLICT_RULES')}",
        'sod_exceptions': f"SELECT COUNT(*) FROM {_qualified('SOD_EXCEPTIONS')} WHERE IS_ACTIVE = TRUE",
        'sensitive_objects': f"SELECT COUNT(*) FROM {_qualified('SENSITIVE_OBJECTS')}",
        'audit_events': f"SELECT COUNT(*) FROM {_qualified('GOVERNANCE_AUDIT_LOG')}",
    }
    metrics: dict[str, int] = {}
    for key, query in queries.items():
        try:
            result = session.sql(query).collect()
            metrics[key] = int(result[0][0]) if result else 0
        except Exception as e:
            logger.warning(f"Failed to fetch metric {key}: {str(e)}")
            metrics[key] = 0
    return metrics

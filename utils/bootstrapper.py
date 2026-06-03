from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA


@dataclass(frozen=True)
class BootstrapSummary:
    statements_run: int
    database: str
    schema: str


def _qualified(name: str) -> str:
    return f"{GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.{name}"


def qualified_table(name: str) -> str:
    return _qualified(name)


BOOTSTRAP_STATEMENTS = (
    f"CREATE DATABASE IF NOT EXISTS {GOVERNANCE_DATABASE}",
    f"CREATE SCHEMA IF NOT EXISTS {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}",
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('RBAC_ROLE_DEFINITIONS')} (
        ROLE_NAME VARCHAR NOT NULL,
        TRUST_CODE VARCHAR,
        ROLE_SCOPE VARCHAR NOT NULL,
        ACCESS_LEVEL VARCHAR,
        ROLE_TYPE VARCHAR,
        DATABASE_NAME VARCHAR,
        SCHEMA_NAME VARCHAR,
        PARENT_ROLE_NAME VARCHAR,
        IS_BESPOKE BOOLEAN DEFAULT FALSE,
        IS_ENABLED BOOLEAN DEFAULT TRUE,
        SOURCE_MODEL VARCHAR DEFAULT 'GOVSPHERE',
        NOTES VARCHAR,
        UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('RBAC_ROLE_BINDINGS')} (
        ROLE_NAME VARCHAR NOT NULL,
        GRANTEE_TYPE VARCHAR NOT NULL,
        GRANTEE_NAME VARCHAR NOT NULL,
        BINDING_REASON VARCHAR,
        IS_EXCEPTION BOOLEAN DEFAULT FALSE,
        APPROVED_BY VARCHAR,
        UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('RLS_POLICY_DEFINITIONS')} (
        POLICY_NAME VARCHAR NOT NULL,
        TARGET_DATABASE VARCHAR,
        TARGET_SCHEMA VARCHAR,
        TARGET_TABLE VARCHAR,
        FILTER_COLUMN VARCHAR,
        ENTITLED_ROLE_NAME VARCHAR,
        FILTER_EXPRESSION VARCHAR,
        IS_ACTIVE BOOLEAN DEFAULT TRUE,
        UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('SOD_RULES')} (
        RULE_ID VARCHAR NOT NULL,
        RULE_NAME VARCHAR NOT NULL,
        ROLE_NAME_A VARCHAR NOT NULL,
        ROLE_NAME_B VARCHAR NOT NULL,
        RISK_LEVEL VARCHAR NOT NULL,
        EXCEPTION_ALLOWED BOOLEAN DEFAULT FALSE,
        DESCRIPTION VARCHAR,
        UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('SOD_EXCEPTIONS')} (
        USER_NAME VARCHAR NOT NULL,
        ROLE_NAME_A VARCHAR NOT NULL,
        ROLE_NAME_B VARCHAR NOT NULL,
        APPROVED_BY VARCHAR NOT NULL,
        EXPIRES_AT TIMESTAMP_TZ NOT NULL,
        JUSTIFICATION VARCHAR NOT NULL,
        UPDATED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('DRIFT_FINDINGS')} (
        FINDING_ID VARCHAR NOT NULL,
        FINDING_TYPE VARCHAR NOT NULL,
        TARGET_OBJECT VARCHAR NOT NULL,
        STATUS VARCHAR NOT NULL,
        DETAILS VARCHAR,
        DETECTED_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
        RESOLVED_AT TIMESTAMP_TZ
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS {_qualified('GOVERNANCE_AUDIT_LOG')} (
        EVENT_AT TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
        ACTOR VARCHAR,
        ACTION_TYPE VARCHAR,
        TARGET_OBJECT VARCHAR,
        EXECUTION_STATUS VARCHAR,
        DETAILS VARCHAR,
        SQL_EXECUTED VARCHAR
    )
    """,
    f"""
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
    """,
)


def run_bootstrap_sequence(session: Any) -> BootstrapSummary:
    for statement in BOOTSTRAP_STATEMENTS:
        session.sql(statement).collect()
    return BootstrapSummary(
        statements_run=len(BOOTSTRAP_STATEMENTS),
        database=GOVERNANCE_DATABASE,
        schema=GOVERNANCE_SCHEMA,
    )


def fetch_overview_metrics(session: Any) -> dict[str, int]:
    queries = {
        'managed_roles': f"SELECT COUNT(*) FROM {_qualified('RBAC_ROLE_DEFINITIONS')}",
        'role_bindings': f"SELECT COUNT(*) FROM {_qualified('RBAC_ROLE_BINDINGS')}",
        'active_rls_policies': (
            f"SELECT COUNT(*) FROM {_qualified('RLS_POLICY_DEFINITIONS')} WHERE IS_ACTIVE = TRUE"
        ),
        'open_drift_findings': (
            f"SELECT COUNT(*) FROM {_qualified('DRIFT_FINDINGS')} WHERE STATUS = 'OPEN'"
        ),
    }
    metrics: dict[str, int] = {}
    for key, query in queries.items():
        try:
            metrics[key] = int(session.sql(query).collect()[0][0])
        except Exception:
            metrics[key] = 0
    return metrics

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RoleDefinition:
    role_name: str
    trust_code: str | None
    role_scope: str
    access_level: str | None
    role_type: str
    database_name: str | None
    schema_name: str | None
    parent_role_name: str | None
    is_bespoke: bool
    is_enabled: bool
    source_model: str
    notes: str | None

    def to_record(self) -> dict[str, Any]:
        return {
            'ROLE_NAME': self.role_name,
            'TRUST_CODE': self.trust_code,
            'ROLE_SCOPE': self.role_scope,
            'ACCESS_LEVEL': self.access_level,
            'ROLE_TYPE': self.role_type,
            'DATABASE_NAME': self.database_name,
            'SCHEMA_NAME': self.schema_name,
            'PARENT_ROLE_NAME': self.parent_role_name,
            'IS_BESPOKE': self.is_bespoke,
            'IS_ENABLED': self.is_enabled,
            'SOURCE_MODEL': self.source_model,
            'NOTES': self.notes,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'RoleDefinition':
        return cls(
            role_name=str(record.get('ROLE_NAME', '')),
            trust_code=record.get('TRUST_CODE'),
            role_scope=str(record.get('ROLE_SCOPE', '')),
            access_level=record.get('ACCESS_LEVEL'),
            role_type=str(record.get('ROLE_TYPE', '')),
            database_name=record.get('DATABASE_NAME'),
            schema_name=record.get('SCHEMA_NAME'),
            parent_role_name=record.get('PARENT_ROLE_NAME'),
            is_bespoke=bool(record.get('IS_BESPOKE', False)),
            is_enabled=bool(record.get('IS_ENABLED', True)),
            source_model=str(record.get('SOURCE_MODEL', 'GOVSPHERE')),
            notes=record.get('NOTES'),
        )


@dataclass(frozen=True)
class RoleBinding:
    role_name: str
    grantee_type: str
    grantee_name: str
    binding_reason: str | None
    is_exception: bool
    approved_by: str | None

    def to_record(self) -> dict[str, Any]:
        return {
            'ROLE_NAME': self.role_name,
            'GRANTEE_TYPE': self.grantee_type,
            'GRANTEE_NAME': self.grantee_name,
            'BINDING_REASON': self.binding_reason,
            'IS_EXCEPTION': self.is_exception,
            'APPROVED_BY': self.approved_by,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'RoleBinding':
        return cls(
            role_name=str(record.get('ROLE_NAME', '')),
            grantee_type=str(record.get('GRANTEE_TYPE', 'ROLE')),
            grantee_name=str(record.get('GRANTEE_NAME', '')),
            binding_reason=record.get('BINDING_REASON'),
            is_exception=bool(record.get('IS_EXCEPTION', False)),
            approved_by=record.get('APPROVED_BY'),
        )


@dataclass(frozen=True)
class RlsPolicy:
    policy_name: str
    target_database: str | None
    target_schema: str | None
    target_table: str
    filter_column: str
    entitled_role_name: str | None
    filter_expression: str | None
    is_active: bool

    def to_record(self) -> dict[str, Any]:
        return {
            'POLICY_NAME': self.policy_name,
            'TARGET_DATABASE': self.target_database,
            'TARGET_SCHEMA': self.target_schema,
            'TARGET_TABLE': self.target_table,
            'FILTER_COLUMN': self.filter_column,
            'ENTITLED_ROLE_NAME': self.entitled_role_name,
            'FILTER_EXPRESSION': self.filter_expression,
            'IS_ACTIVE': self.is_active,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'RlsPolicy':
        return cls(
            policy_name=str(record.get('POLICY_NAME', '')),
            target_database=record.get('TARGET_DATABASE'),
            target_schema=record.get('TARGET_SCHEMA'),
            target_table=str(record.get('TARGET_TABLE', '')),
            filter_column=str(record.get('FILTER_COLUMN', '')),
            entitled_role_name=record.get('ENTITLED_ROLE_NAME'),
            filter_expression=record.get('FILTER_EXPRESSION'),
            is_active=bool(record.get('IS_ACTIVE', True)),
        )


@dataclass(frozen=True)
class SodRule:
    rule_id: str
    rule_name: str
    role_name_a: str
    role_name_b: str
    risk_level: str
    exception_allowed: bool
    description: str | None

    def to_record(self) -> dict[str, Any]:
        return {
            'RULE_ID': self.rule_id,
            'RULE_NAME': self.rule_name,
            'ROLE_NAME_A': self.role_name_a,
            'ROLE_NAME_B': self.role_name_b,
            'RISK_LEVEL': self.risk_level,
            'EXCEPTION_ALLOWED': self.exception_allowed,
            'DESCRIPTION': self.description,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'SodRule':
        return cls(
            rule_id=str(record.get('RULE_ID', '')),
            rule_name=str(record.get('RULE_NAME', '')),
            role_name_a=str(record.get('ROLE_NAME_A', '')),
            role_name_b=str(record.get('ROLE_NAME_B', '')),
            risk_level=str(record.get('RISK_LEVEL', 'MEDIUM')),
            exception_allowed=bool(record.get('EXCEPTION_ALLOWED', False)),
            description=record.get('DESCRIPTION'),
        )


@dataclass(frozen=True)
class SodException:
    user_name: str
    role_name_a: str
    role_name_b: str
    approved_by: str
    expires_at: str
    justification: str

    def to_record(self) -> dict[str, Any]:
        return {
            'USER_NAME': self.user_name,
            'ROLE_NAME_A': self.role_name_a,
            'ROLE_NAME_B': self.role_name_b,
            'APPROVED_BY': self.approved_by,
            'EXPIRES_AT': self.expires_at,
            'JUSTIFICATION': self.justification,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'SodException':
        return cls(
            user_name=str(record.get('USER_NAME', '')),
            role_name_a=str(record.get('ROLE_NAME_A', '')),
            role_name_b=str(record.get('ROLE_NAME_B', '')),
            approved_by=str(record.get('APPROVED_BY', '')),
            expires_at=str(record.get('EXPIRES_AT', '')),
            justification=str(record.get('JUSTIFICATION', '')),
        )


@dataclass(frozen=True)
class DriftFinding:
    finding_id: str
    finding_type: str
    target_object: str
    status: str
    details: str
    detected_at: str | None = None
    resolved_at: str | None = None

    def to_record(self) -> dict[str, Any]:
        return {
            'FINDING_ID': self.finding_id,
            'FINDING_TYPE': self.finding_type,
            'TARGET_OBJECT': self.target_object,
            'STATUS': self.status,
            'DETAILS': self.details,
            'DETECTED_AT': self.detected_at,
            'RESOLVED_AT': self.resolved_at,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'DriftFinding':
        return cls(
            finding_id=str(record.get('FINDING_ID', '')),
            finding_type=str(record.get('FINDING_TYPE', '')),
            target_object=str(record.get('TARGET_OBJECT', '')),
            status=str(record.get('STATUS', 'OPEN')),
            details=str(record.get('DETAILS', '')),
            detected_at=record.get('DETECTED_AT'),
            resolved_at=record.get('RESOLVED_AT'),
        )


@dataclass(frozen=True)
class AuditEvent:
    event_at: str
    actor: str
    action_type: str
    target_object: str
    execution_status: str
    details: str
    sql_executed: str | None = None

    def to_record(self) -> dict[str, Any]:
        return {
            'EVENT_AT': self.event_at,
            'ACTOR': self.actor,
            'ACTION_TYPE': self.action_type,
            'TARGET_OBJECT': self.target_object,
            'EXECUTION_STATUS': self.execution_status,
            'DETAILS': self.details,
            'SQL_EXECUTED': self.sql_executed,
        }

    @classmethod
    def from_record(cls, record: dict[str, Any]) -> 'AuditEvent':
        return cls(
            event_at=str(record.get('EVENT_AT', '')),
            actor=str(record.get('ACTOR', 'APP_USER')),
            action_type=str(record.get('ACTION_TYPE', 'UNKNOWN')),
            target_object=str(record.get('TARGET_OBJECT', '')),
            execution_status=str(record.get('EXECUTION_STATUS', 'UNKNOWN')),
            details=str(record.get('DETAILS', '')),
            sql_executed=record.get('SQL_EXECUTED'),
        )


@dataclass(frozen=True)
class LegacyRoleCandidate:
    raw_role_name: str
    pattern: str
    suggested_scope: str
    trust_code: str | None = None
    suggested_role_type: str | None = None
    database_name: str | None = None
    schema_name: str | None = None
    access_level: str | None = None

    def to_record(self) -> dict[str, Any]:
        return {
            'raw_role_name': self.raw_role_name,
            'pattern': self.pattern,
            'suggested_scope': self.suggested_scope,
            'trust_code': self.trust_code,
            'suggested_role_type': self.suggested_role_type,
            'database_name': self.database_name,
            'schema_name': self.schema_name,
            'access_level': self.access_level,
        }


@dataclass(frozen=True)
class DocumentationEntry:
    name: str
    path: str
    content: str

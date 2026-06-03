from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA


@dataclass(frozen=True)
class TableSpec:
    name: str
    columns: tuple[str, ...]
    key_fields: tuple[str, ...]


TABLE_SPECS = {
    'RBAC_ROLE_DEFINITIONS': TableSpec(
        name='RBAC_ROLE_DEFINITIONS',
        columns=(
            'ROLE_NAME', 'TRUST_CODE', 'ROLE_SCOPE', 'ACCESS_LEVEL', 'ROLE_TYPE', 'DATABASE_NAME',
            'SCHEMA_NAME', 'PARENT_ROLE_NAME', 'IS_BESPOKE', 'IS_ENABLED', 'SOURCE_MODEL', 'NOTES',
        ),
        key_fields=('ROLE_NAME',),
    ),
    'RBAC_ROLE_BINDINGS': TableSpec(
        name='RBAC_ROLE_BINDINGS',
        columns=('ROLE_NAME', 'GRANTEE_TYPE', 'GRANTEE_NAME', 'BINDING_REASON', 'IS_EXCEPTION', 'APPROVED_BY'),
        key_fields=('ROLE_NAME', 'GRANTEE_TYPE', 'GRANTEE_NAME'),
    ),
    'RLS_POLICY_DEFINITIONS': TableSpec(
        name='RLS_POLICY_DEFINITIONS',
        columns=(
            'POLICY_NAME', 'TARGET_DATABASE', 'TARGET_SCHEMA', 'TARGET_TABLE',
            'FILTER_COLUMN', 'ENTITLED_ROLE_NAME', 'FILTER_EXPRESSION', 'IS_ACTIVE',
        ),
        key_fields=('POLICY_NAME',),
    ),
    'SOD_RULES': TableSpec(
        name='SOD_RULES',
        columns=('RULE_ID', 'RULE_NAME', 'ROLE_NAME_A', 'ROLE_NAME_B', 'RISK_LEVEL', 'EXCEPTION_ALLOWED', 'DESCRIPTION'),
        key_fields=('RULE_ID',),
    ),
    'SOD_EXCEPTIONS': TableSpec(
        name='SOD_EXCEPTIONS',
        columns=('USER_NAME', 'ROLE_NAME_A', 'ROLE_NAME_B', 'APPROVED_BY', 'EXPIRES_AT', 'JUSTIFICATION'),
        key_fields=('USER_NAME', 'ROLE_NAME_A', 'ROLE_NAME_B'),
    ),
    'DRIFT_FINDINGS': TableSpec(
        name='DRIFT_FINDINGS',
        columns=('FINDING_ID', 'FINDING_TYPE', 'TARGET_OBJECT', 'STATUS', 'DETAILS', 'DETECTED_AT', 'RESOLVED_AT'),
        key_fields=('FINDING_ID',),
    ),
    'GOVERNANCE_AUDIT_LOG': TableSpec(
        name='GOVERNANCE_AUDIT_LOG',
        columns=('EVENT_AT', 'ACTOR', 'ACTION_TYPE', 'TARGET_OBJECT', 'EXECUTION_STATUS', 'DETAILS', 'SQL_EXECUTED'),
        key_fields=('EVENT_AT', 'ACTION_TYPE', 'TARGET_OBJECT'),
    ),
}


class StateStore(ABC):
    @abstractmethod
    def get_namespace(self, namespace: str, default_factory: Callable[[], dict[str, list[dict[str, Any]]]]) -> dict[str, list[dict[str, Any]]]:
        raise NotImplementedError

    @abstractmethod
    def set_namespace(self, namespace: str, value: dict[str, list[dict[str, Any]]]) -> None:
        raise NotImplementedError


class DictStateStore(StateStore):
    def __init__(self, backing_store: dict[str, Any] | None = None) -> None:
        self.backing_store = backing_store if backing_store is not None else {}

    def get_namespace(self, namespace: str, default_factory: Callable[[], dict[str, list[dict[str, Any]]]]) -> dict[str, list[dict[str, Any]]]:
        if namespace not in self.backing_store:
            self.backing_store[namespace] = default_factory()
        return self.backing_store[namespace]

    def set_namespace(self, namespace: str, value: dict[str, list[dict[str, Any]]]) -> None:
        self.backing_store[namespace] = value


class StreamlitStateStore(StateStore):
    def _session_state(self):
        import streamlit as st
        return st.session_state

    def get_namespace(self, namespace: str, default_factory: Callable[[], dict[str, list[dict[str, Any]]]]) -> dict[str, list[dict[str, Any]]]:
        session_state = self._session_state()
        if namespace not in session_state:
            session_state[namespace] = default_factory()
        return session_state[namespace]

    def set_namespace(self, namespace: str, value: dict[str, list[dict[str, Any]]]) -> None:
        self._session_state()[namespace] = value


class RecordBackend(ABC):
    @abstractmethod
    def save(self, spec: TableSpec, record: dict[str, Any]) -> None:
        raise NotImplementedError

    @abstractmethod
    def replace_all(self, spec: TableSpec, records: list[dict[str, Any]]) -> None:
        raise NotImplementedError

    @abstractmethod
    def load_all(self, spec: TableSpec) -> list[dict[str, Any]]:
        raise NotImplementedError


class LocalRecordBackend(RecordBackend):
    def __init__(self, state_store: StateStore, namespace: str = 'govsphere_records') -> None:
        self.state_store = state_store
        self.namespace = namespace

    def _default_namespace(self) -> dict[str, list[dict[str, Any]]]:
        return {spec.name: [] for spec in TABLE_SPECS.values()}

    def _store(self) -> dict[str, list[dict[str, Any]]]:
        return self.state_store.get_namespace(self.namespace, self._default_namespace)

    def save(self, spec: TableSpec, record: dict[str, Any]) -> None:
        records = self.load_all(spec)
        records = [
            existing for existing in records
            if any(existing.get(field) != record.get(field) for field in spec.key_fields)
        ]
        records.append(dict(record))
        store = self._store()
        store[spec.name] = records
        self.state_store.set_namespace(self.namespace, store)

    def replace_all(self, spec: TableSpec, records: list[dict[str, Any]]) -> None:
        store = self._store()
        store[spec.name] = [dict(record) for record in records]
        self.state_store.set_namespace(self.namespace, store)

    def load_all(self, spec: TableSpec) -> list[dict[str, Any]]:
        return list(self._store().get(spec.name, []))


class SnowflakeBackend(RecordBackend):
    def __init__(self, session: Any) -> None:
        self.session = session

    @staticmethod
    def _literal(value: Any) -> str:
        if value is None:
            return 'NULL'
        if isinstance(value, bool):
            return 'TRUE' if value else 'FALSE'
        escaped = str(value).replace("'", "''")
        return f"'{escaped}'"

    @staticmethod
    def _rows_to_dicts(rows: list[Any]) -> list[dict[str, Any]]:
        output: list[dict[str, Any]] = []
        for row in rows:
            if hasattr(row, 'as_dict'):
                output.append(row.as_dict())
            else:
                output.append(dict(row))
        return output

    def _qualified(self, table_name: str) -> str:
        return f"{GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.{table_name}"

    def save(self, spec: TableSpec, record: dict[str, Any]) -> None:
        where_clause = ' AND '.join(
            f"{field} = {self._literal(record.get(field))}" for field in spec.key_fields
        )
        columns = ', '.join(spec.columns)
        values = ', '.join(self._literal(record.get(column)) for column in spec.columns)
        self.session.sql(f"DELETE FROM {self._qualified(spec.name)} WHERE {where_clause}").collect()
        self.session.sql(
            f"INSERT INTO {self._qualified(spec.name)} ({columns}) VALUES ({values})"
        ).collect()

    def replace_all(self, spec: TableSpec, records: list[dict[str, Any]]) -> None:
        self.session.sql(f"DELETE FROM {self._qualified(spec.name)}").collect()
        for record in records:
            self.save(spec, record)

    def load_all(self, spec: TableSpec) -> list[dict[str, Any]]:
        rows = self.session.sql(f"SELECT {', '.join(spec.columns)} FROM {self._qualified(spec.name)}").collect()
        return self._rows_to_dicts(rows)


class GovernanceRepository:
    def __init__(self, local_backend: RecordBackend, remote_backend: RecordBackend | None = None) -> None:
        self.local_backend = local_backend
        self.remote_backend = remote_backend

    @classmethod
    def with_streamlit_state(cls, session: Any | None = None) -> 'GovernanceRepository':
        local_backend = LocalRecordBackend(StreamlitStateStore())
        remote_backend = SnowflakeBackend(session) if session is not None else None
        return cls(local_backend=local_backend, remote_backend=remote_backend)

    @classmethod
    def with_state_store(cls, state_store: StateStore, session: Any | None = None) -> 'GovernanceRepository':
        local_backend = LocalRecordBackend(state_store)
        remote_backend = SnowflakeBackend(session) if session is not None else None
        return cls(local_backend=local_backend, remote_backend=remote_backend)

    def save(self, table_name: str, record: dict[str, Any]) -> None:
        spec = TABLE_SPECS[table_name]
        normalized = {column: record.get(column) for column in spec.columns}
        self.local_backend.save(spec, normalized)
        if self.remote_backend is not None:
            self.remote_backend.save(spec, normalized)

    def replace_all(self, table_name: str, records: list[dict[str, Any]]) -> None:
        spec = TABLE_SPECS[table_name]
        normalized = [{column: record.get(column) for column in spec.columns} for record in records]
        self.local_backend.replace_all(spec, normalized)
        if self.remote_backend is not None:
            self.remote_backend.replace_all(spec, normalized)

    def load_all(self, table_name: str) -> list[dict[str, Any]]:
        spec = TABLE_SPECS[table_name]
        if self.remote_backend is not None:
            try:
                records = self.remote_backend.load_all(spec)
                self.local_backend.replace_all(spec, records)
                return records
            except Exception:
                pass
        return self.local_backend.load_all(spec)

    def count(self, table_name: str, predicate: Callable[[dict[str, Any]], bool] | None = None) -> int:
        records = self.load_all(table_name)
        if predicate is None:
            return len(records)
        return sum(1 for record in records if predicate(record))

"""Read-only SQL preview for stored RLS, masking and tag-based policies.

Builds the DDL that deploying the existing stored policies would run, using the
provider execution gateways' identifier-validating builders. Nothing here ever
executes DDL; the only provider call is the read-only column-type lookup the
real deployment path also makes. A policy that cannot be rendered is reported
with the reason instead of being silently dropped or faked.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.domain.column_level_security.masking_sql import (
    UnsupportedMaskingStrategyError,
    build_masking_expression,
)
from src.domain.column_level_security.models import ColumnPermissionType
from src.domain.column_level_security.services import CLSService
from src.domain.core.exceptions import AppError
from src.infrastructure.sql_identifiers import validate_identifier

POLICY_TYPES = ("RLS", "MASKING", "TAG")


@dataclass
class PreviewItem:
    """SQL (or the reason there is none) for one stored policy."""
    policy_name: str
    target: str
    statements: list[str] = field(default_factory=list)
    error: str | None = None


@dataclass
class SQLPreview:
    """Preview of every stored policy of one type."""
    policy_type: str
    available: bool
    reason: str | None = None
    items: list[PreviewItem] = field(default_factory=list)

    @property
    def sql(self) -> str:
        """All rendered statements, one policy block after another."""
        blocks = []
        for item in self.items:
            if item.statements:
                blocks.append(
                    f"-- {item.policy_name} ({item.target})\n" + "\n".join(item.statements)
                )
        return "\n\n".join(blocks)

    def to_dict(self) -> dict[str, Any]:
        """Serialise for the API."""
        return {
            "policy_type": self.policy_type,
            "available": self.available,
            "reason": self.reason,
            "sql": self.sql,
            "items": [item.__dict__ for item in self.items],
        }


def _quote_value(value: str) -> str:
    """A SQL string literal."""
    return "'" + value.replace("'", "''") + "'"


class PolicySQLPreviewService:
    """Renders deployment SQL for stored policies without executing it."""

    def __init__(self, rls_service: Any, cls_service: Any, governance_service: Any) -> None:
        """Initialize the component."""
        self.rls_service = rls_service
        self.cls_service = cls_service
        self.governance_service = governance_service

    def preview(self, policy_type: str) -> SQLPreview:
        """Preview ``RLS``, ``MASKING`` or ``TAG`` policies."""
        kind = policy_type.upper()
        if kind == "RLS":
            return self._rls()
        if kind == "MASKING":
            return self._masking()
        if kind == "TAG":
            return self._tags()
        raise ValueError(f"Unknown policy type '{policy_type}'; expected one of {POLICY_TYPES}")

    # ------------------------------------------------------------------ RLS

    def _rls(self) -> SQLPreview:
        gateway = getattr(self.rls_service, "execution_gateway", None)
        if gateway is None:
            return SQLPreview(
                "RLS", False,
                "SQL generation is not available: no row-access execution gateway is configured "
                "for the connected provider.",
            )
        listed = self.rls_service.get_all_policies()
        if not listed.success:
            return SQLPreview("RLS", False, "; ".join(listed.errors or ["Could not read policies"]))

        preview = SQLPreview("RLS", True)
        for policy in listed.value or []:
            if (policy.policy_type or "").upper() != "ROW_ACCESS":
                continue
            target = f"{policy.database_name}.{policy.schema_name}.{policy.table_name}"
            item = PreviewItem(policy.policy_name, target)
            preview.items.append(item)
            try:
                item.statements = self._rls_statements(gateway, policy)
            except (ValueError, AppError) as e:
                item.error = str(e)
        return preview

    @staticmethod
    def _rls_statements(gateway: Any, policy: Any) -> list[str]:
        if not policy.database_name or not policy.schema_name:
            raise ValueError("Policy has no database/schema, so it is a governance record only")
        if not policy.columns_affected:
            raise ValueError("Policy lists no affected columns to build a typed argument list from")
        types = gateway.get_column_types(
            policy.database_name, policy.schema_name, policy.table_name)
        if not types:
            raise ValueError(
                "Could not read the table's columns "
                "(check the table exists and the role can see it)"
            )
        columns = []
        for column in policy.columns_affected:
            data_type = types.get(column.upper())
            if not data_type:
                raise ValueError(f"Column '{column}' was not found on {policy.table_name}")
            columns.append((column, data_type))
        return [
            gateway.sql_create_row_access_policy(
                policy.database_name, policy.schema_name, policy.policy_name,
                columns, policy.expression, policy.description or ""),
            gateway.sql_add_row_access_policy_to_table(
                policy.database_name, policy.schema_name, policy.table_name,
                policy.policy_name, [c for c, _ in columns]),
        ]

    # -------------------------------------------------------------- MASKING

    def _masking(self) -> SQLPreview:
        gateway = getattr(self.cls_service, "execution_gateway", None)
        if gateway is None:
            return SQLPreview(
                "MASKING", False,
                "SQL generation is not available: no masking execution gateway is configured "
                "for the connected provider.",
            )
        repo = getattr(self.cls_service, "policy_repository", None)
        try:
            policies = repo.find_all() if repo is not None else list(
                self.cls_service.policies.values())
        except AppError as e:
            return SQLPreview("MASKING", False, f"Could not read policies: {e}")

        preview = SQLPreview("MASKING", True)
        for policy in policies:
            for rule in policy.masking_rules:
                target = (
                    f"{policy.database_name}.{policy.schema_name}"
                    f".{policy.table_name}.{rule.column_id}"
                )
                item = PreviewItem(
                    CLSService.masking_policy_name(policy.table_name, rule.column_id), target
                )
                preview.items.append(item)
                try:
                    item.statements = self._masking_statements(
                        gateway, policy, rule, item.policy_name
                    )
                except (ValueError, AppError) as e:
                    item.error = str(e)
        return preview

    @staticmethod
    def _masking_statements(gateway: Any, policy: Any, rule: Any, name: str) -> list[str]:
        if not policy.database_name or not policy.schema_name:
            raise ValueError("Policy has no database/schema, so it is a governance record only")
        types = gateway.get_column_types(
            policy.database_name, policy.schema_name, policy.table_name)
        data_type = types.get(rule.column_id.upper()) if types else None
        if not data_type:
            raise ValueError(f"Could not determine the data type of column '{rule.column_id}'")
        unmask_roles = [
            p.grantee_name for p in policy.permissions
            if p.column_id == rule.column_id and p.grantee_type == "ROLE"
            and p.permission_type == ColumnPermissionType.ALLOW.value
        ]
        try:
            expression = build_masking_expression(rule.strategy, data_type, unmask_roles)
        except UnsupportedMaskingStrategyError as e:
            raise ValueError(str(e)) from e
        return [
            gateway.sql_create_masking_policy(
                policy.database_name, policy.schema_name, name,
                data_type, expression, rule.description or ""),
            gateway.sql_set_masking_policy_on_column(
                policy.database_name, policy.schema_name, policy.table_name,
                rule.column_id, name),
        ]

    # ------------------------------------------------------------------ TAG

    def _tags(self) -> SQLPreview:
        if getattr(self.cls_service, "execution_gateway", None) is None:
            return SQLPreview(
                "TAG", False,
                "SQL generation is not available: tag statements are only rendered for a "
                "connected Snowflake account.",
            )
        listed = self.governance_service.list_bindings()
        if not listed.success:
            return SQLPreview("TAG", False, "; ".join(listed.errors or ["Could not read bindings"]))
        preview = SQLPreview("TAG", True)
        for binding in listed.value or []:
            item = PreviewItem(binding.policy_id, binding.asset_name)
            preview.items.append(item)
            try:
                item.statements = self._tag_statements(binding)
            except ValueError as e:
                item.error = str(e)
        return preview

    @staticmethod
    def _qualified(name: str, kind: str) -> str:
        return ".".join(validate_identifier(part, kind) for part in name.split("."))

    def _tag_statements(self, binding: Any) -> list[str]:
        tag = self._qualified(binding.tag_key, "tag name")
        policy = self._qualified(binding.policy_id, "masking policy name")
        parts = binding.asset_name.split(".")
        if len(parts) == 3:
            asset = f"ALTER TABLE {self._qualified(binding.asset_name, 'object name')}"
        elif len(parts) == 4:
            table = self._qualified(".".join(parts[:3]), "object name")
            column = validate_identifier(parts[3], "column name")
            asset = f"ALTER TABLE {table} MODIFY COLUMN {column}"
        else:
            raise ValueError(
                "Asset must be DATABASE.SCHEMA.TABLE or DATABASE.SCHEMA.TABLE.COLUMN "
                f"(got '{binding.asset_name}')")
        return [
            f"CREATE TAG IF NOT EXISTS {tag};",
            f"ALTER TAG {tag} SET MASKING POLICY {policy};",
            f"{asset} SET TAG {tag} = {_quote_value(binding.tag_value)};",
        ]

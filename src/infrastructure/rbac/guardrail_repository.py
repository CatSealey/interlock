"""Guardrail Repository - Persist guardrail rules to the control layer"""

from typing import Any, Dict, List, Mapping, Optional
import logging
import json
from src.domain.rbac.guardrail_service import GuardrailRule, RuleAction, RuleSeverity
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory
from src.infrastructure.databases.errors import DRIVER_ERRORS, raise_for_execute_error

logger = logging.getLogger(__name__)


class GuardrailRuleRepository:
    """Repository for storing and retrieving guardrail rules"""

    def __init__(
        self,
        client: DatabaseClientProtocol,
        control_schema: Optional[ControlSchema] = None,
        dialect: Optional[SqlDialectProtocol] = None,
    ) -> None:
        """Initialize the component."""
        self.client = client
        self.control_schema = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        self.table = self.control_schema.table("GUARDRAIL_RULES")

    # ------------------------------------------------------------------
    # Row conversion
    # ------------------------------------------------------------------

    @staticmethod
    def _decode_json_column(raw: Any, fallback: Any) -> Any:
        """Decode a JSON-encoded column, falling back on malformed content."""
        if not raw:
            return fallback
        if not isinstance(raw, str):
            return raw
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return fallback

    def _rule_from_row(self, row_obj: Any) -> GuardrailRule:
        """Convert a single cursor row into a GuardrailRule."""
        row = dict(row_obj)
        return GuardrailRule(
            rule_id=str(row.get('RULE_ID', '')),
            name=str(row.get('NAME', '')),
            description=str(row.get('DESCRIPTION', '')),
            rule_type=str(row.get('RULE_TYPE', '')),
            enabled=bool(row.get('ENABLED', True)),
            condition=self._decode_json_column(row.get('CONDITION'), {}),
            action=RuleAction(row.get('ACTION', 'warn')),
            severity=RuleSeverity(row.get('SEVERITY', 'medium')),
            created_at=str(row.get('CREATED_AT', '')),
            updated_at=str(row.get('UPDATED_AT', '')),
            created_by=str(row.get('CREATED_BY')) if row.get('CREATED_BY') else None,
            tags=self._decode_json_column(row.get('TAGS'), []),
        )

    def _query_rules(self, where: Optional[Mapping[str, Any]], context: str) -> List[GuardrailRule]:
        """Run a filtered read and convert every row, skipping unparseable ones."""
        try:
            sql, params = self.dialect.select_rows(
                self.table, where=where, order_by="CREATED_AT", descending=True
            )
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error('Query error (%s): %s', context, error)
                return []

            rules: List[GuardrailRule] = []
            if cursor:
                for row_obj in cursor.fetchall():
                    try:
                        rules.append(self._rule_from_row(row_obj))
                    except DRIVER_ERRORS as row_error:
                        logger.error('Error parsing guardrail rule row: %s', row_error)
            return rules

        except DRIVER_ERRORS as e:
            logger.error('Failed to fetch guardrail rules (%s): %s', context, str(e), exc_info=True)
            return []

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def save(self, rule: GuardrailRule) -> GuardrailRule:
        """Persist guardrail rule"""
        try:
            values: Dict[str, Any] = {
                "RULE_ID": rule.rule_id,
                "NAME": rule.name,
                "DESCRIPTION": rule.description,
                "RULE_TYPE": rule.rule_type,
                "ENABLED": rule.enabled,
                "CONDITION": json.dumps(rule.condition) if rule.condition else "{}",
                "ACTION": rule.action.value,
                "SEVERITY": rule.severity.value,
                "CREATED_AT": rule.created_at,
                "UPDATED_AT": rule.updated_at,
                "CREATED_BY": rule.created_by,
                "TAGS": json.dumps(rule.tags) if rule.tags else "[]",
            }
            sql, params = self.dialect.upsert_row(
                self.table,
                key_columns=("RULE_ID",),
                values=values,
                immutable_columns=("CREATED_AT",),
            )
            _, error = self.client.execute(sql, params)

            if error:
                raise_for_execute_error(
                    error,
                    f"save guardrail rule '{rule.rule_id}'",
                    details={"rule_id": rule.rule_id},
                )

            logger.info('Successfully saved guardrail rule %s', rule.rule_id)
            return rule

        except DRIVER_ERRORS as e:
            logger.error(
                'Failed to save guardrail rule %s: %s',
                rule.rule_id, str(e), exc_info=True)
            raise

    def find_all(self) -> List[GuardrailRule]:
        """Get all guardrail rules"""
        return self._query_rules(None, "all")

    def find_by_type(self, rule_type: str) -> List[GuardrailRule]:
        """Find guardrail rules by type"""
        return self._query_rules({"RULE_TYPE": rule_type}, f"type={rule_type}")

    def find_enabled(self) -> List[GuardrailRule]:
        """Find all enabled guardrail rules"""
        return self._query_rules({"ENABLED": True}, "enabled")

    def find_by_id(self, rule_id: str) -> Optional[GuardrailRule]:
        """Find guardrail rule by ID"""
        rules = self._query_rules({"RULE_ID": rule_id}, f"id={rule_id}")
        return rules[0] if rules else None

    def delete(self, rule_id: str) -> bool:
        """Delete guardrail rule by ID"""
        try:
            sql, params = self.dialect.delete_rows(self.table, {"RULE_ID": rule_id})
            _, error = self.client.execute(sql, params)
            if error:
                logger.error('Failed to delete guardrail rule %s: %s', rule_id, error)
                return False

            logger.info('Successfully deleted guardrail rule %s', rule_id)
            return True

        except DRIVER_ERRORS as e:
            logger.error('Failed to delete guardrail rule %s: %s', rule_id, str(e))
            return False

"""Guardrail Repository - Persist guardrail rules to Snowflake"""

from typing import List, Optional, Dict, Any
import logging
import json
from src.domain.rbac.guardrail_service import GuardrailRule, RuleAction, RuleSeverity
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)


class GuardrailRuleRepository:
    """Repository for storing and retrieving guardrail rules"""

    def __init__(self, client: SnowflakeClient) -> None:
        self.client = client
        self.table = "INTERLOCK_DB.INTERLOCK_CONTROLS.GUARDRAIL_RULES"

    def save(self, rule: GuardrailRule) -> GuardrailRule:
        """Persist guardrail rule to Snowflake"""
        try:
            condition_json = json.dumps(rule.condition) if rule.condition else "{}"
            tags_json = json.dumps(rule.tags) if rule.tags else "[]"

            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{rule.rule_id}' as RULE_ID,
                '{rule.name}' as NAME,
                '{rule.description}' as DESCRIPTION,
                '{rule.rule_type}' as RULE_TYPE,
                {rule.enabled} as ENABLED,
                '{condition_json}' as CONDITION,
                '{rule.action.value}' as ACTION,
                '{rule.severity.value}' as SEVERITY,
                '{rule.created_at}' as CREATED_AT,
                '{rule.updated_at}' as UPDATED_AT,
                {f"'{rule.created_by}'" if rule.created_by else 'NULL'} as CREATED_BY,
                '{tags_json}' as TAGS
            ) s
            ON t.RULE_ID = s.RULE_ID
            WHEN MATCHED THEN UPDATE SET
                NAME = s.NAME,
                DESCRIPTION = s.DESCRIPTION,
                RULE_TYPE = s.RULE_TYPE,
                ENABLED = s.ENABLED,
                CONDITION = s.CONDITION,
                ACTION = s.ACTION,
                SEVERITY = s.SEVERITY,
                UPDATED_AT = s.UPDATED_AT,
                CREATED_BY = s.CREATED_BY,
                TAGS = s.TAGS
            WHEN NOT MATCHED THEN INSERT
                (RULE_ID, NAME, DESCRIPTION, RULE_TYPE, ENABLED, CONDITION, ACTION, SEVERITY, CREATED_AT, UPDATED_AT, CREATED_BY, TAGS)
                VALUES (s.RULE_ID, s.NAME, s.DESCRIPTION, s.RULE_TYPE, s.ENABLED, s.CONDITION, s.ACTION, s.SEVERITY, s.CREATED_AT, s.UPDATED_AT, s.CREATED_BY, s.TAGS)
            """
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Failed to save guardrail rule {rule.rule_id}: {error}")
                raise Exception(f"Snowflake error: {error}")

            logger.info(f"Successfully saved guardrail rule {rule.rule_id}")
            return rule

        except Exception as e:
            logger.error(f"Failed to save guardrail rule {rule.rule_id}: {str(e)}", exc_info=True)
            raise

    def find_all(self) -> List[GuardrailRule]:
        """Get all guardrail rules"""
        try:
            sql = f"SELECT * FROM {self.table} ORDER BY CREATED_AT DESC"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return []

            rules = []
            if cursor:
                rows = cursor.fetchall()
                for row_obj in rows:
                    try:
                        row = dict(row_obj)
                        condition = {}
                        if row.get('CONDITION'):
                            try:
                                condition = json.loads(str(row.get('CONDITION')))
                            except json.JSONDecodeError:
                                pass

                        tags = []
                        if row.get('TAGS'):
                            try:
                                tags = json.loads(str(row.get('TAGS')))
                            except json.JSONDecodeError:
                                pass

                        rule = GuardrailRule(
                            rule_id=str(row.get('RULE_ID', '')),
                            name=str(row.get('NAME', '')),
                            description=str(row.get('DESCRIPTION', '')),
                            rule_type=str(row.get('RULE_TYPE', '')),
                            enabled=bool(row.get('ENABLED', True)),
                            condition=condition,
                            action=RuleAction(row.get('ACTION', 'warn')),
                            severity=RuleSeverity(row.get('SEVERITY', 'medium')),
                            created_at=str(row.get('CREATED_AT', '')),
                            updated_at=str(row.get('UPDATED_AT', '')),
                            created_by=str(row.get('CREATED_BY')) if row.get('CREATED_BY') else None,
                            tags=tags,
                        )
                        rules.append(rule)
                    except Exception as row_error:
                        logger.error(f"Error parsing guardrail rule row: {row_error}")

            return rules

        except Exception as e:
            logger.error(f"Failed to fetch guardrail rules: {str(e)}", exc_info=True)
            return []

    def find_by_id(self, rule_id: str) -> Optional[GuardrailRule]:
        """Find guardrail rule by ID"""
        try:
            sql = f"SELECT * FROM {self.table} WHERE RULE_ID = '{rule_id}' LIMIT 1"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return None

            if cursor:
                rows = cursor.fetchall()
                if rows and len(rows) > 0:
                    row = dict(rows[0])
                    condition = {}
                    if row.get('CONDITION'):
                        try:
                            condition = json.loads(str(row.get('CONDITION')))
                        except json.JSONDecodeError:
                            pass

                    tags = []
                    if row.get('TAGS'):
                        try:
                            tags = json.loads(str(row.get('TAGS')))
                        except json.JSONDecodeError:
                            pass

                    return GuardrailRule(
                        rule_id=str(row.get('RULE_ID', '')),
                        name=str(row.get('NAME', '')),
                        description=str(row.get('DESCRIPTION', '')),
                        rule_type=str(row.get('RULE_TYPE', '')),
                        enabled=bool(row.get('ENABLED', True)),
                        condition=condition,
                        action=RuleAction(row.get('ACTION', 'warn')),
                        severity=RuleSeverity(row.get('SEVERITY', 'medium')),
                        created_at=str(row.get('CREATED_AT', '')),
                        updated_at=str(row.get('UPDATED_AT', '')),
                        created_by=str(row.get('CREATED_BY')) if row.get('CREATED_BY') else None,
                        tags=tags,
                    )

            return None

        except Exception as e:
            logger.error(f"Failed to find guardrail rule {rule_id}: {str(e)}", exc_info=True)
            return None

    def find_by_type(self, rule_type: str) -> List[GuardrailRule]:
        """Find guardrail rules by type"""
        try:
            sql = f"SELECT * FROM {self.table} WHERE RULE_TYPE = '{rule_type}' ORDER BY CREATED_AT DESC"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return []

            rules = []
            if cursor:
                rows = cursor.fetchall()
                for row_obj in rows:
                    try:
                        row = dict(row_obj)
                        condition = {}
                        if row.get('CONDITION'):
                            try:
                                condition = json.loads(str(row.get('CONDITION')))
                            except json.JSONDecodeError:
                                pass

                        tags = []
                        if row.get('TAGS'):
                            try:
                                tags = json.loads(str(row.get('TAGS')))
                            except json.JSONDecodeError:
                                pass

                        rule = GuardrailRule(
                            rule_id=str(row.get('RULE_ID', '')),
                            name=str(row.get('NAME', '')),
                            description=str(row.get('DESCRIPTION', '')),
                            rule_type=str(row.get('RULE_TYPE', '')),
                            enabled=bool(row.get('ENABLED', True)),
                            condition=condition,
                            action=RuleAction(row.get('ACTION', 'warn')),
                            severity=RuleSeverity(row.get('SEVERITY', 'medium')),
                            created_at=str(row.get('CREATED_AT', '')),
                            updated_at=str(row.get('UPDATED_AT', '')),
                            created_by=str(row.get('CREATED_BY')) if row.get('CREATED_BY') else None,
                            tags=tags,
                        )
                        rules.append(rule)
                    except Exception as row_error:
                        logger.error(f"Error parsing guardrail rule row: {row_error}")

            return rules

        except Exception as e:
            logger.error(f"Failed to find guardrail rules by type {rule_type}: {str(e)}", exc_info=True)
            return []

    def delete(self, rule_id: str) -> bool:
        """Delete guardrail rule by ID"""
        try:
            sql = f"DELETE FROM {self.table} WHERE RULE_ID = '{rule_id}'"
            self.client.execute(sql)
            logger.info(f"Successfully deleted guardrail rule {rule_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to delete guardrail rule {rule_id}: {str(e)}")
            return False

    def find_enabled(self) -> List[GuardrailRule]:
        """Find all enabled guardrail rules"""
        try:
            sql = f"SELECT * FROM {self.table} WHERE ENABLED = TRUE ORDER BY CREATED_AT DESC"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return []

            rules = []
            if cursor:
                rows = cursor.fetchall()
                for row_obj in rows:
                    try:
                        row = dict(row_obj)
                        condition = {}
                        if row.get('CONDITION'):
                            try:
                                condition = json.loads(str(row.get('CONDITION')))
                            except json.JSONDecodeError:
                                pass

                        tags = []
                        if row.get('TAGS'):
                            try:
                                tags = json.loads(str(row.get('TAGS')))
                            except json.JSONDecodeError:
                                pass

                        rule = GuardrailRule(
                            rule_id=str(row.get('RULE_ID', '')),
                            name=str(row.get('NAME', '')),
                            description=str(row.get('DESCRIPTION', '')),
                            rule_type=str(row.get('RULE_TYPE', '')),
                            enabled=bool(row.get('ENABLED', True)),
                            condition=condition,
                            action=RuleAction(row.get('ACTION', 'warn')),
                            severity=RuleSeverity(row.get('SEVERITY', 'medium')),
                            created_at=str(row.get('CREATED_AT', '')),
                            updated_at=str(row.get('UPDATED_AT', '')),
                            created_by=str(row.get('CREATED_BY')) if row.get('CREATED_BY') else None,
                            tags=tags,
                        )
                        rules.append(rule)
                    except Exception as row_error:
                        logger.error(f"Error parsing guardrail rule row: {row_error}")

            return rules

        except Exception as e:
            logger.error(f"Failed to find enabled guardrail rules: {str(e)}", exc_info=True)
            return []

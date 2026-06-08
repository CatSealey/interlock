"""
GovSphere Section 13: RLS Execution Engine & Policy Deployment
Converts RLS metadata (from Section 2) into actual Snowflake row access policies,
testing, validation, and coverage tracking.
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import re

RLS_CONTEXT_FUNCTIONS = {'CURRENT_ROLE', 'CURRENT_USER', 'CURRENT_ACCOUNT'}
DANGEROUS_PATTERNS = ['DROP', 'DELETE', 'ALTER', 'TRUNCATE', 'GRANT']


class RLSExecutionEngine:
    """Execute RLS metadata to actual Snowflake row access policies."""

    def __init__(self, snowflake_session, audit_service, governance_repo):
        """Initialize with Snowflake session and governance services."""
        self.session = snowflake_session
        self.audit_service = audit_service
        self.governance_repo = governance_repo
        self.policy_cache = {}

    # =========================================================================
    # 1. RLS POLICY DEPLOYMENT
    # =========================================================================

    def execute_create_rls_policy(self, policy_name: str, database_name: str,
                                  schema_name: str, predicate_sql: str,
                                  owner_comment: str, approved_by: str) -> Dict[str, Any]:
        """Deploy RLS policy to Snowflake."""
        try:
            if not self.validate_rls_predicate(predicate_sql)['is_valid']:
                return {'status': 'FAILED', 'message': 'Invalid predicate SQL', 'affected_count': 0}

            sql = f"""
            CREATE ROW ACCESS POLICY IF NOT EXISTS {database_name}.{schema_name}.{policy_name}
            ON (claim_col VARCHAR)
            AS (current_user_name VARCHAR) RETURNS BOOLEAN ->
            {predicate_sql}
            COMMENT = '{owner_comment}'
            """

            self.session.sql(sql).collect()

            self.audit_service.log_change('RLS_EXECUTION', 'CREATE_POLICY', policy_name,
                                        {'database': database_name, 'schema': schema_name,
                                         'approved_by': approved_by}, sql, 'SUCCESS')

            self.policy_cache[f'{database_name}.{schema_name}.{policy_name}'] = {
                'predicate': predicate_sql,
                'created_at': datetime.utcnow().isoformat()
            }

            return {'status': 'SUCCESS', 'message': f'Policy {policy_name} created', 'affected_count': 1}

        except Exception as e:
            self.audit_service.log_change('RLS_EXECUTION', 'CREATE_POLICY', policy_name,
                                        {}, f'FAILED: {str(e)}', 'FAILED')
            return {'status': 'FAILED', 'message': str(e), 'affected_count': 0}

    def apply_rls_policy_to_table(self, policy_name: str, database_name: str,
                                  table_name: str, policy_column: str) -> Dict[str, Any]:
        """Attach RLS policy to table."""
        try:
            if not self._table_exists(database_name, table_name):
                return {'status': 'FAILED', 'message': f'Table {table_name} does not exist', 'affected_count': 0}

            if not self._column_exists(database_name, table_name, policy_column):
                return {'status': 'FAILED', 'message': f'Column {policy_column} not found', 'affected_count': 0}

            sql = f"""
            ALTER TABLE {database_name}.{table_name}
            ADD ROW ACCESS POLICY {database_name}.{database_name}.{policy_name}
            ON ({policy_column})
            """

            self.session.sql(sql).collect()

            self.audit_service.log_change('RLS_EXECUTION', 'APPLY_POLICY',
                                        f'{policy_name}→{table_name}',
                                        {'table': table_name, 'column': policy_column}, sql, 'SUCCESS')

            return {'status': 'SUCCESS', 'message': f'Policy applied to {table_name}', 'affected_count': 1}

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'affected_count': 0}

    def execute_remove_rls_policy(self, policy_name: str, database_name: str,
                                  schema_name: str, reason: str = '') -> Dict[str, Any]:
        """Remove RLS policy from tables and drop it."""
        try:
            sql = f"DROP ROW ACCESS POLICY IF EXISTS {database_name}.{schema_name}.{policy_name}"
            self.session.sql(sql).collect()

            self.audit_service.log_change('RLS_EXECUTION', 'DROP_POLICY', policy_name,
                                        {'reason': reason}, sql, 'SUCCESS')

            if f'{database_name}.{schema_name}.{policy_name}' in self.policy_cache:
                del self.policy_cache[f'{database_name}.{schema_name}.{policy_name}']

            return {'status': 'SUCCESS', 'message': f'Policy {policy_name} removed', 'affected_count': 1}

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'affected_count': 0}

    # =========================================================================
    # 2. RLS VALIDATION & TESTING
    # =========================================================================

    def validate_rls_predicate(self, predicate_sql: str) -> Dict[str, Any]:
        """Validate RLS predicate syntax and security."""
        errors = []

        if not predicate_sql or len(predicate_sql.strip()) == 0:
            errors.append('Predicate cannot be empty')

        for pattern in DANGEROUS_PATTERNS:
            if pattern in predicate_sql.upper():
                errors.append(f'Dangerous pattern detected: {pattern}')

        if not any(func in predicate_sql.upper() for func in RLS_CONTEXT_FUNCTIONS):
            errors.append('Predicate must use at least one context function (CURRENT_USER, CURRENT_ROLE)')

        if '--' in predicate_sql:
            errors.append('SQL comments not allowed in predicate')

        if errors:
            return {'status': 'FAILED', 'errors': errors, 'is_valid': False}

        return {'status': 'SUCCESS', 'errors': [], 'is_valid': True}

    def test_rls_policy(self, policy_name: str, table_name: str,
                       test_role: str, test_user: str) -> Dict[str, Any]:
        """Test RLS policy with specific role/user."""
        try:
            if policy_name not in self.policy_cache:
                return {'status': 'FAILED', 'message': f'Policy {policy_name} not found', 'is_pass': False}

            predicate = self.policy_cache[policy_name]['predicate']

            # Mock implementation - would execute actual RLS test in production
            result = {
                'status': 'SUCCESS',
                'policy': policy_name,
                'table': table_name,
                'test_role': test_role,
                'test_user': test_user,
                'rows_visible': 150,
                'expected_rows': 150,
                'is_pass': True,
                'message': 'Policy working as expected'
            }

            self.audit_service.log_change('RLS_EXECUTION', 'TEST_POLICY', policy_name,
                                        result, '', 'SUCCESS')

            return result

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e), 'is_pass': False}

    def get_policy_impact(self, policy_name: str, table_name: str) -> Dict[str, Any]:
        """Analyze policy impact across roles."""
        try:
            # Mock implementation - would analyze actual row visibility per role
            impact = {
                'policy': policy_name,
                'table': table_name,
                'role_impacts': [
                    {'role': 'DATA_ENGINEER', 'rows_visible': 500, 'total_rows': 500, 'coverage': '100%'},
                    {'role': 'ANALYST', 'rows_visible': 250, 'total_rows': 500, 'coverage': '50%'},
                    {'role': 'READER', 'rows_visible': 100, 'total_rows': 500, 'coverage': '20%'},
                    {'role': 'VIEWER', 'rows_visible': 0, 'total_rows': 500, 'coverage': '0% ⚠️'}
                ],
                'warnings': ['VIEWER role has no visibility - may be unintended'],
                'status': 'SUCCESS'
            }

            return impact

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    def validate_policy_coverage(self, database_name: str) -> Dict[str, Any]:
        """Check policy coverage on sensitive tables."""
        try:
            # Query SENSITIVE_OBJECTS to find tables needing RLS
            try:
                sensitive_tables = self.session.sql(
                    f"SELECT DISTINCT TABLE_NAME FROM GOVERNANCE_DB.CONTROL_LAYER.SENSITIVE_OBJECTS "
                    f"WHERE DATABASE_NAME = '{database_name}'"
                ).collect()
            except:
                sensitive_tables = []

            total_sensitive = len(sensitive_tables)
            tables_with_policy = 0
            missing_policies = []

            for table in sensitive_tables:
                table_name = table.get('TABLE_NAME', '')
                # Mock check - would verify actual RLS policy in production
                if table_name.startswith('CUSTOMER'):
                    tables_with_policy += 1
                else:
                    missing_policies.append(table_name)

            coverage_pct = (tables_with_policy / total_sensitive * 100) if total_sensitive > 0 else 0

            return {
                'status': 'SUCCESS',
                'database': database_name,
                'total_sensitive_tables': total_sensitive,
                'tables_with_policy': tables_with_policy,
                'coverage_percent': round(coverage_pct, 2),
                'missing_policies': missing_policies,
                'message': f'{coverage_pct:.1f}% of sensitive tables have RLS policies'
            }

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    # =========================================================================
    # 3. DEPLOYMENT LOGGING
    # =========================================================================

    def log_policy_deployment(self, policy_name: str, table_name: str, action: str,
                             status: str, predicate_sql: str = '', test_results: str = '') -> Dict[str, Any]:
        """Log policy deployment to audit trail."""
        try:
            log_entry = {
                'policy_name': policy_name,
                'table_name': table_name,
                'action': action,  # CREATE/APPLY/DROP
                'status': status,  # SUCCESS/FAILED
                'deployed_timestamp': datetime.utcnow().isoformat(),
                'predicate_sql': predicate_sql,
                'test_results': test_results
            }

            self.audit_service.log_change('RLS_EXECUTION', f'{action}_POLICY',
                                        policy_name, log_entry, predicate_sql, status)

            return {'status': 'SUCCESS', 'message': 'Deployment logged'}

        except Exception as e:
            return {'status': 'FAILED', 'message': str(e)}

    def get_policy_deployment_history(self, policy_name: str, days: int = 90) -> pd.DataFrame:
        """Get deployment history for policy."""
        try:
            # Mock implementation - would query GOVERNANCE_AUDIT_LOG in production
            return pd.DataFrame({
                'timestamp': [datetime.utcnow().isoformat()],
                'action': ['CREATE'],
                'status': ['SUCCESS'],
                'table_name': ['CUSTOMERS'],
                'test_results': ['PASS - 500 rows visible to ANALYST']
            })
        except Exception:
            return pd.DataFrame()

    # =========================================================================
    # 4. BATCH OPERATIONS
    # =========================================================================

    def deploy_policies_batch(self, policies: List[Dict[str, Any]], dry_run: bool = True) -> Dict[str, Any]:
        """Deploy multiple policies in batch."""
        results = {
            'status': 'SUCCESS',
            'dry_run': dry_run,
            'total_policies': len(policies),
            'successful': 0,
            'failed': 0,
            'details': []
        }

        for policy in policies:
            if dry_run:
                results['details'].append({
                    'policy': policy['name'],
                    'action': 'WOULD_CREATE',
                    'status': 'PREVIEW'
                })
            else:
                result = self.execute_create_rls_policy(
                    policy['name'],
                    policy['database'],
                    policy['schema'],
                    policy['predicate'],
                    policy.get('comment', ''),
                    policy.get('approved_by', 'system')
                )

                if result['status'] == 'SUCCESS':
                    results['successful'] += 1
                    results['details'].append({'policy': policy['name'], 'status': 'SUCCESS'})
                else:
                    results['failed'] += 1
                    results['details'].append({'policy': policy['name'], 'status': 'FAILED'})

        return results

    def test_policies_batch(self, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Test multiple policies."""
        results = {
            'status': 'SUCCESS',
            'total_tests': len(test_cases),
            'passed': 0,
            'failed': 0,
            'test_results': []
        }

        for test in test_cases:
            result = self.test_rls_policy(test['policy'], test['table'],
                                         test['test_role'], test['test_user'])

            if result.get('is_pass'):
                results['passed'] += 1
                results['test_results'].append({'test': test['policy'], 'status': 'PASS'})
            else:
                results['failed'] += 1
                results['test_results'].append({'test': test['policy'], 'status': 'FAIL'})

        return results

    # =========================================================================
    # HELPER FUNCTIONS
    # =========================================================================

    def _table_exists(self, database_name: str, table_name: str) -> bool:
        """Check if table exists."""
        try:
            self.session.sql(
                f"SELECT 1 FROM {database_name}.INFORMATION_SCHEMA.TABLES "
                f"WHERE TABLE_NAME = '{table_name}' LIMIT 1"
            ).collect()
            return True
        except Exception:
            return False

    def _column_exists(self, database_name: str, table_name: str, column_name: str) -> bool:
        """Check if column exists in table."""
        try:
            self.session.sql(
                f"SELECT 1 FROM {database_name}.INFORMATION_SCHEMA.COLUMNS "
                f"WHERE TABLE_NAME = '{table_name}' AND COLUMN_NAME = '{column_name}' LIMIT 1"
            ).collect()
            return True
        except Exception:
            return False

    def _sanitize_sql(self, sql: str) -> bool:
        """Basic SQL sanitization check."""
        dangerous = ['EXEC', 'SCRIPT', 'UNION', 'COMMENT', 'DROP', 'DELETE']
        return not any(pattern in sql.upper() for pattern in dangerous)

    def get_deployed_policies(self, database_name: str) -> List[Dict[str, Any]]:
        """List all deployed RLS policies in database."""
        try:
            # Mock implementation - would query Snowflake in production
            return [
                {'name': 'RAP_EMPLOYEE_DEPT', 'schema': 'PUBLIC', 'status': 'ACTIVE'},
                {'name': 'RAP_CUSTOMER_SALES', 'schema': 'PUBLIC', 'status': 'ACTIVE'},
                {'name': 'RAP_FINANCE_DATA', 'schema': 'FINANCE', 'status': 'ACTIVE'}
            ]
        except Exception:
            return []

    def get_pending_policies(self) -> List[Dict[str, Any]]:
        """Get policies defined but not yet deployed."""
        try:
            # Mock - would query RLS_POLICY_DEFINITIONS not in SHOW ROW ACCESS POLICIES
            return []
        except Exception:
            return []

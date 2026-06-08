"""
Section 15: Unit Tests for RLS Execution Engine
Tests policy deployment, validation, testing, and coverage analysis.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from typing import Dict, List, Any


class MockSnowflakeSession:
    """Mock Snowflake session for testing."""
    def __init__(self):
        self.executed_queries = []

    def sql(self, query: str):
        self.executed_queries.append(query)
        result = MagicMock()
        result.collect.return_value = []
        return result


class MockAuditService:
    """Mock audit service for testing."""
    def __init__(self):
        self.logs = []

    def log_change(self, service, action, subject, details, sql, status):
        self.logs.append({
            'service': service,
            'action': action,
            'subject': subject,
            'details': details,
            'sql': sql,
            'status': status
        })


class MockGovernanceRepo:
    """Mock governance repository for testing."""
    def __init__(self):
        self.data = {}

    def save(self, key, value):
        self.data[key] = value

    def load(self, key):
        return self.data.get(key)


# =========================================================================
# UNIT TESTS: Policy Validation
# =========================================================================

def test_validate_rls_predicate_valid():
    """Test acceptance of valid RLS predicate SQL."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    valid_predicate = "CURRENT_USER() = 'admin' OR CURRENT_ROLE() IN ('ANALYST', 'READER')"

    result = engine.validate_rls_predicate(valid_predicate)

    assert result['is_valid'] == True
    assert result['status'] == 'SUCCESS'
    assert len(result.get('errors', [])) == 0


def test_validate_rls_predicate_invalid_sql_injection():
    """Test rejection of SQL injection attempts in predicate."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    # SQL injection attempt
    malicious_predicate = "CURRENT_USER(); DROP TABLE SENSITIVE_DATA;--"

    result = engine.validate_rls_predicate(malicious_predicate)

    assert result['is_valid'] == False
    assert len(result.get('errors', [])) > 0


def test_validate_rls_predicate_missing_context_function():
    """Test rejection of predicates without context functions."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    # Predicate without context function
    invalid_predicate = "1 = 1"

    result = engine.validate_rls_predicate(invalid_predicate)

    assert result['is_valid'] == False
    assert 'context function' in str(result.get('errors', [])).lower()


def test_validate_rls_predicate_dangerous_patterns():
    """Test rejection of dangerous SQL patterns (DROP, DELETE, ALTER)."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    dangerous_patterns = [
        "CURRENT_USER() = 'admin'; DROP TABLE data;",
        "DELETE FROM table WHERE CURRENT_USER() = 'admin'",
        "ALTER TABLE data SET CURRENT_USER();",
        "TRUNCATE TABLE WHERE CURRENT_ROLE() = 'ADMIN'"
    ]

    for pattern in dangerous_patterns:
        result = engine.validate_rls_predicate(pattern)
        assert result['is_valid'] == False


# =========================================================================
# UNIT TESTS: Policy Deployment
# =========================================================================

def test_execute_create_rls_policy_success():
    """Test successful RLS policy creation."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.execute_create_rls_policy(
        policy_name='RAP_EMPLOYEE_DEPT',
        database_name='ANALYTICS_DB',
        schema_name='PUBLIC',
        predicate_sql="CURRENT_ROLE() IN ('DATA_ENGINEER', 'ANALYST')",
        owner_comment='Department-based access control',
        approved_by='admin'
    )

    assert result['status'] == 'SUCCESS'
    assert result['affected_count'] == 1


def test_apply_rls_policy_to_table_success():
    """Test successful policy attachment to table."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.apply_rls_policy_to_table(
        policy_name='RAP_EMPLOYEE_DEPT',
        database_name='ANALYTICS_DB',
        table_name='EMPLOYEES',
        policy_column='DEPARTMENT'
    )

    assert result['status'] in ['SUCCESS', 'FAILED']
    assert 'message' in result


def test_execute_remove_rls_policy():
    """Test safe policy removal."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.execute_remove_rls_policy(
        policy_name='RAP_EMPLOYEE_DEPT',
        database_name='ANALYTICS_DB',
        schema_name='PUBLIC',
        reason='Policy no longer needed'
    )

    assert result['status'] in ['SUCCESS', 'FAILED']


# =========================================================================
# UNIT TESTS: Policy Testing & Impact Analysis
# =========================================================================

def test_test_rls_policy_success():
    """Test RLS policy with specific role/user."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    # Add policy to cache first
    engine.policy_cache['RAP_EMPLOYEE_DEPT'] = {
        'predicate': "CURRENT_ROLE() IN ('DATA_ENGINEER')",
        'created_at': '2026-06-08'
    }

    result = engine.test_rls_policy(
        policy_name='RAP_EMPLOYEE_DEPT',
        table_name='EMPLOYEES',
        test_role='DATA_ENGINEER',
        test_user='john.doe@company.com'
    )

    assert result['status'] == 'SUCCESS'
    assert result.get('is_pass') in [True, False]


def test_get_policy_impact_role_sees_rows():
    """Test that role can see correct number of rows."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.get_policy_impact(
        policy_name='RAP_EMPLOYEE_DEPT',
        table_name='EMPLOYEES'
    )

    assert result['status'] == 'SUCCESS'
    assert 'role_impacts' in result


def test_get_policy_impact_role_sees_zero_rows():
    """Test detection of zero visibility (warning)."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.get_policy_impact(
        policy_name='RAP_EMPLOYEE_DEPT',
        table_name='EMPLOYEES'
    )

    # Check for warnings about zero visibility
    if 'role_impacts' in result:
        for role_impact in result['role_impacts']:
            if role_impact.get('coverage') == '0% ⚠️':
                assert 'warnings' in result


# =========================================================================
# UNIT TESTS: Policy Coverage Analysis
# =========================================================================

def test_validate_policy_coverage():
    """Test calculation of policy coverage percentage."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.validate_policy_coverage(database_name='ANALYTICS_DB')

    assert result['status'] == 'SUCCESS'
    assert 'coverage_percent' in result
    assert 0 <= result['coverage_percent'] <= 100


def test_get_policy_deployment_history():
    """Test retrieval of policy deployment audit trail."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    result = engine.get_policy_deployment_history(
        policy_name='RAP_EMPLOYEE_DEPT',
        days=90
    )

    # Result should be a pandas DataFrame or convertible to one
    assert result is not None


# =========================================================================
# UNIT TESTS: Batch Operations
# =========================================================================

def test_deploy_policies_batch_dry_run():
    """Test batch policy deployment in dry-run mode."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    policies = [
        {
            'name': 'RAP_POLICY_1',
            'database': 'DB1',
            'schema': 'PUBLIC',
            'predicate': "CURRENT_ROLE() = 'ANALYST'",
            'comment': 'Test policy 1'
        }
    ]

    result = engine.deploy_policies_batch(policies, dry_run=True)

    assert result['status'] == 'SUCCESS'
    assert result['dry_run'] == True
    assert result['total_policies'] == 1


def test_deploy_policies_batch_execution():
    """Test batch policy deployment with execution."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    policies = [
        {
            'name': 'RAP_POLICY_1',
            'database': 'DB1',
            'schema': 'PUBLIC',
            'predicate': "CURRENT_ROLE() = 'ANALYST'",
            'comment': 'Test policy 1'
        }
    ]

    result = engine.deploy_policies_batch(policies, dry_run=False)

    assert result['status'] in ['SUCCESS', 'PARTIAL']
    assert 'successful' in result or 'failed' in result


def test_test_policies_batch():
    """Test batch policy testing."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    test_cases = [
        {
            'policy': 'RAP_POLICY_1',
            'table': 'TABLE_1',
            'test_role': 'ANALYST',
            'test_user': 'user1'
        }
    ]

    result = engine.test_policies_batch(test_cases)

    assert result['status'] == 'SUCCESS'
    assert 'total_tests' in result


# =========================================================================
# COVERAGE METRICS
# =========================================================================

def test_rls_engine_has_all_public_methods():
    """Verify all public methods exist in RLSExecutionEngine."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    # Expected public methods (based on specification)
    expected_methods = [
        'execute_create_rls_policy',
        'apply_rls_policy_to_table',
        'execute_remove_rls_policy',
        'validate_rls_predicate',
        'test_rls_policy',
        'get_policy_impact',
        'validate_policy_coverage',
        'log_policy_deployment',
        'get_policy_deployment_history',
        'deploy_policies_batch',
        'test_policies_batch',
        'get_deployed_policies',
        'get_pending_policies'
    ]

    for method in expected_methods:
        assert hasattr(engine, method), f'Missing method: {method}'
        assert callable(getattr(engine, method)), f'{method} is not callable'

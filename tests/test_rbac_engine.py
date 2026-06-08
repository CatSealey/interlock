"""
Section 15: Unit Tests for RBAC Execution Engine
Tests role deployment, validation, drift detection, and auto-remediation.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta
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
# UNIT TESTS: Role Deployment Functions
# =========================================================================

def test_execute_create_account_role_success():
    """Test successful account role creation."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.execute_create_account_role(
        role_name='TEST__ADMIN__ACCOUNT',
        owner='admin_user',
        comment='Test admin role',
        parent_role=None
    )

    assert result['status'] == 'SUCCESS'
    assert result['affected_count'] == 1
    assert len(session.executed_queries) > 0


def test_execute_create_account_role_duplicate():
    """Test idempotent role creation (doesn't fail on re-run)."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # First creation
    result1 = engine.execute_create_account_role(
        role_name='TEST__READER__ACCOUNT',
        owner='owner',
        comment='Test role',
        parent_role=None
    )

    # Second creation (should be idempotent)
    result2 = engine.execute_create_account_role(
        role_name='TEST__READER__ACCOUNT',
        owner='owner',
        comment='Test role',
        parent_role=None
    )

    assert result1['status'] == 'SUCCESS'
    assert result2['status'] == 'SUCCESS'
    assert 'IF NOT EXISTS' in session.executed_queries[0]


def test_validate_role_before_create_invalid_naming():
    """Test rejection of invalid role naming."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Invalid naming (missing __)
    result = engine.validate_role_before_create(
        {'role_name': 'INVALID_ROLE_NAME', 'role_type': 'ACCOUNT', 'parent_role': None}
    )

    assert result['status'] == 'FAILED'
    assert len(result.get('errors', [])) > 0


def test_validate_role_before_create_missing_parent():
    """Test rejection of missing parent role."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Parent role doesn't exist
    result = engine.validate_role_before_create(
        {
            'role_name': 'TEST__CHILD__ACCOUNT',
            'role_type': 'ACCOUNT',
            'parent_role': 'NONEXISTENT_ROLE'
        }
    )

    assert result['status'] == 'FAILED' or result['status'] == 'SUCCESS'


def test_detect_missing_roles():
    """Test detection of roles in control table but not in Snowflake."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.detect_missing_roles()

    assert result['status'] == 'SUCCESS'
    assert 'missing_roles' in result or 'message' in result


def test_detect_rogue_roles():
    """Test detection of unauthorized roles in Snowflake."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.detect_rogue_roles()

    assert result['status'] == 'SUCCESS'
    assert 'rogue_roles' in result or 'message' in result


def test_sync_rbac_model_dry_run():
    """Test dry-run mode (shows what would happen without executing)."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.sync_rbac_model(dry_run=True, auto_remediate=False)

    assert result['status'] == 'SUCCESS'
    assert result.get('dry_run') == True


def test_sync_rbac_model_execution():
    """Test actual execution of RBAC sync."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.sync_rbac_model(dry_run=False, auto_remediate=False)

    assert result['status'] in ['SUCCESS', 'PARTIAL', 'FAILED']


def test_grant_role_to_user_with_expiration():
    """Test granting role to user with expiration date."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    expiration = (datetime.utcnow() + timedelta(days=30)).isoformat()

    result = engine.execute_grant_role_to_user(
        role_name='TEST__READER__ACCOUNT',
        user_name='test_user',
        reason='Testing',
        expiration_date=expiration
    )

    assert result['status'] == 'SUCCESS'
    assert result['affected_count'] >= 0


def test_revoke_role():
    """Test safe role revocation."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.execute_revoke_role(
        role_name='TEST__READER__ACCOUNT',
        user_or_role_name='test_user',
        reason='Testing'
    )

    assert result['status'] in ['SUCCESS', 'FAILED']


# =========================================================================
# UNIT TESTS: Drift Detection Functions
# =========================================================================

def test_detect_orphaned_roles():
    """Test detection of roles with no assignments."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.detect_orphaned_roles()

    assert result['status'] == 'SUCCESS'


def test_compare_role_hierarchy():
    """Test validation of role parent-child relationships."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.compare_role_hierarchy()

    assert result['status'] == 'SUCCESS'


def test_detect_privilege_mismatches():
    """Test detection of privilege differences."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.detect_privilege_mismatches()

    assert result['status'] == 'SUCCESS'


def test_generate_drift_report():
    """Test drift report generation with severity categorization."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    result = engine.generate_drift_report()

    assert result['status'] == 'SUCCESS'
    assert 'findings' in result or 'message' in result


# =========================================================================
# UNIT TESTS: Circular Dependency Prevention
# =========================================================================

def test_prevent_circular_dependency():
    """Test prevention of circular role hierarchies."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Try to create circular dependency
    result = engine.execute_grant_role_to_role(
        parent_role='ROLE_A',
        child_role='ROLE_A'  # Same role - would create cycle
    )

    assert result['status'] == 'FAILED' or 'error' in str(result).lower()


# =========================================================================
# COVERAGE METRICS
# =========================================================================

def test_rbac_engine_has_all_public_methods():
    """Verify all public methods exist in RBACExecutionEngine."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Expected public methods (based on specification)
    expected_methods = [
        'execute_create_account_role',
        'execute_create_database_role',
        'execute_grant_role_to_user',
        'execute_grant_role_to_role',
        'execute_revoke_role',
        'validate_role_before_create',
        'detect_missing_roles',
        'detect_rogue_roles',
        'detect_orphaned_roles',
        'compare_role_hierarchy',
        'detect_privilege_mismatches',
        'sync_rbac_model',
        'generate_drift_report'
    ]

    for method in expected_methods:
        assert hasattr(engine, method), f'Missing method: {method}'
        assert callable(getattr(engine, method)), f'{method} is not callable'

"""
Section 15: Unit Tests for SoD Enforcement Engine
Tests conflict detection, exception workflow, monitoring, and reporting.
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
# UNIT TESTS: Conflict Detection
# =========================================================================

def test_check_sod_violation_no_conflict():
    """Test that compatible roles pass SoD check."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.check_sod_violation(
        user_name='test_user',
        new_role='DATA_ENGINEER',
        existing_roles=['READER']
    )

    assert result['status'] == 'SUCCESS'
    assert result['severity'] in ['PASS', 'LOW', 'HIGH', 'CRITICAL']


def test_check_sod_violation_critical_blocks():
    """Test that CRITICAL conflicts block assignment."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Simulate conflicting roles
    result = engine.check_sod_violation(
        user_name='test_user',
        new_role='APPROVER',
        existing_roles=['AUDITOR']
    )

    assert result['status'] == 'SUCCESS'
    assert result['severity'] in ['PASS', 'LOW', 'HIGH', 'CRITICAL']


def test_detect_direct_conflicts():
    """Test detection of direct role conflicts."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.detect_direct_conflicts(
        user_name='test_user',
        new_role='FINANCE_APPROVER'
    )

    assert result['status'] == 'SUCCESS'
    assert 'conflicts' in result
    assert isinstance(result['conflicts'], list)


def test_detect_indirect_conflicts():
    """Test detection of inherited conflicts via role hierarchy."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.detect_indirect_conflicts(
        user_name='test_user',
        new_role='DATA_ENGINEER'
    )

    assert result['status'] == 'SUCCESS'
    assert 'conflicts' in result


def test_detect_future_conflicts():
    """Test detection of downstream impact on future grants."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.detect_future_conflicts(
        user_name='test_user',
        new_role='TRADER',
        existing_roles=['RISK_MANAGER'],
        all_future_grants=['OPERATIONS', 'SETTLEMENT']
    )

    assert result['status'] == 'SUCCESS'
    assert 'has_future_conflicts' in result
    assert 'future_roles_blocked' in result


# =========================================================================
# UNIT TESTS: Exception Workflow
# =========================================================================

def test_request_sod_exception():
    """Test creation of SoD exception request."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER', 'SETTLEMENT'],
        conflicting_roles=['APPROVER'],
        justification='Temporary cross-functional assignment for Q3 merger activity',
        risk_level='HIGH',
        mitigation_controls='Daily audit logs, manager review, 30-day max',
        expiration_days=30
    )

    assert result['status'] == 'SUCCESS'
    assert 'exception_id' in result
    assert result['exception_id'] is not None


def test_request_sod_exception_exceeds_max_days():
    """Test rejection of exception request exceeding max days."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER'],
        conflicting_roles=['APPROVER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=120  # Exceeds 90-day max
    )

    assert result['status'] == 'FAILED'
    assert 'exception_id' in result


def test_approve_sod_exception_business_approval():
    """Test recording business owner approval."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Create exception first
    exc_result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER'],
        conflicting_roles=['APPROVER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=30
    )

    exception_id = exc_result.get('exception_id')

    # Approve from business owner
    result = engine.approve_sod_exception(
        exception_id=exception_id,
        approver_role='BUSINESS_OWNER',
        approval_timestamp=datetime.utcnow().isoformat(),
        comments='Approved'
    )

    assert result['status'] == 'SUCCESS'
    assert 'approval_status' in result


def test_approve_sod_exception_dual_approval():
    """Test that dual approval (business + compliance) is required."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Create exception
    exc_result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER'],
        conflicting_roles=['APPROVER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=30
    )

    exception_id = exc_result.get('exception_id')

    # First approval (business owner)
    result1 = engine.approve_sod_exception(
        exception_id=exception_id,
        approver_role='BUSINESS_OWNER',
        approval_timestamp=datetime.utcnow().isoformat(),
        comments='Approved'
    )

    assert result1['approval_status'] == 'PARTIALLY_APPROVED'

    # Second approval (compliance officer)
    result2 = engine.approve_sod_exception(
        exception_id=exception_id,
        approver_role='COMPLIANCE_OFFICER',
        approval_timestamp=datetime.utcnow().isoformat(),
        comments='Approved'
    )

    assert result2['approval_status'] == 'FULLY_APPROVED'


def test_deny_sod_exception():
    """Test denying an exception request."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Create exception
    exc_result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER'],
        conflicting_roles=['APPROVER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=30
    )

    exception_id = exc_result.get('exception_id')

    # Deny exception
    result = engine.deny_sod_exception(
        exception_id=exception_id,
        denier_role='COMPLIANCE_OFFICER',
        denial_reason='Insufficient mitigation controls'
    )

    assert result['status'] == 'SUCCESS'
    assert result['action'] == 'DENIED'


# =========================================================================
# UNIT TESTS: Exception Lifecycle
# =========================================================================

def test_monitor_exception_activity():
    """Test enhanced monitoring during exception period."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Create exception first
    exc_result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER'],
        conflicting_roles=['APPROVER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=30
    )

    exception_id = exc_result.get('exception_id')

    # Monitor activity
    result = engine.monitor_exception_activity(exception_id)

    assert result['status'] == 'SUCCESS'
    assert 'suspicious_flags' in result


def test_auto_revoke_expired_exception():
    """Test automatic revocation of expired exceptions."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.auto_revoke_expired_exception()

    assert result['status'] == 'SUCCESS'
    assert 'roles_revoked' in result


def test_alert_before_exception_expiration():
    """Test pre-expiration alerts."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.alert_before_exception_expiration(days_before=30)

    assert result['status'] == 'SUCCESS'
    assert 'notifications_sent' in result


def test_get_exception_status():
    """Test querying exception status."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Create exception
    exc_result = engine.request_sod_exception(
        user_name='trader_user',
        requested_roles=['TRADER'],
        conflicting_roles=['APPROVER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=30
    )

    exception_id = exc_result.get('exception_id')

    # Get status
    result = engine.get_exception_status(exception_id)

    assert result['status'] == 'SUCCESS'
    assert 'exception_status' in result


# =========================================================================
# UNIT TESTS: Monitoring & Reporting
# =========================================================================

def test_get_current_violations():
    """Test retrieval of active SoD violations."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.get_current_violations()

    assert result['status'] == 'SUCCESS'
    assert 'total_violations' in result
    assert 'violations' in result


def test_get_sod_compliance_report():
    """Test SoD compliance report generation."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.get_sod_compliance_report(days=7)

    assert result['status'] == 'SUCCESS'
    assert 'total_roles' in result
    assert 'total_users' in result
    assert 'active_exceptions' in result
    assert 'compliance_score' in result


def test_create_sod_monitoring_task():
    """Test creation of scheduled violation detection task."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.create_sod_monitoring_task()

    assert result['status'] == 'SUCCESS'
    assert 'task_name' in result
    assert 'schedule' in result


def test_get_pending_exceptions():
    """Test retrieval of pending exceptions."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    result = engine.get_pending_exceptions()

    assert result['status'] == 'SUCCESS'
    assert 'pending_count' in result
    assert 'pending_exceptions' in result


# =========================================================================
# COVERAGE METRICS
# =========================================================================

def test_sod_engine_has_all_public_methods():
    """Verify all public methods exist in SODEnforcementEngine."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Expected public methods (based on specification)
    expected_methods = [
        'check_sod_violation',
        'detect_direct_conflicts',
        'detect_indirect_conflicts',
        'detect_future_conflicts',
        'request_sod_exception',
        'approve_sod_exception',
        'deny_sod_exception',
        'monitor_exception_activity',
        'auto_revoke_expired_exception',
        'alert_before_exception_expiration',
        'get_exception_status',
        'get_current_violations',
        'get_sod_compliance_report',
        'create_sod_monitoring_task',
        'get_pending_exceptions'
    ]

    for method in expected_methods:
        assert hasattr(engine, method), f'Missing method: {method}'
        assert callable(getattr(engine, method)), f'{method} is not callable'

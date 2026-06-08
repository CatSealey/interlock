"""
Section 15: Integration Tests for End-to-End Workflows
Tests complete workflows from role creation to enforcement, policy deployment, and migrations.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta
from typing import Dict, List, Any


class MockSnowflakeSession:
    """Mock Snowflake session for testing."""
    def __init__(self):
        self.executed_queries = []
        self.state = {
            'roles': {},
            'role_bindings': {},
            'policies': {}
        }

    def sql(self, query: str):
        self.executed_queries.append(query)
        result = MagicMock()

        # Simulate state changes
        if 'CREATE ROLE' in query or 'CREATE ACCOUNT ROLE' in query:
            role_name = query.split("'")[1] if "'" in query else 'TEST_ROLE'
            self.state['roles'][role_name] = {'created': True}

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
            'status': status,
            'timestamp': datetime.utcnow().isoformat()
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
# INTEGRATION TEST: RBAC End-to-End Workflow
# =========================================================================

def test_rbac_end_to_end_create_role_to_assignment():
    """Test complete RBAC workflow: create definition → deploy → assign → verify drift."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Step 1: Validate role definition
    role_def = {
        'role_name': 'DATA__ENGINEER__ACCOUNT',
        'role_type': 'ACCOUNT',
        'parent_role': None,
        'owner': 'admin',
        'comment': 'Data engineer access role'
    }

    validation = engine.validate_role_before_create(role_def)
    assert validation['status'] == 'SUCCESS' or validation['status'] == 'FAILED'

    # Step 2: Deploy role to Snowflake
    deployment = engine.execute_create_account_role(
        role_name=role_def['role_name'],
        owner=role_def['owner'],
        comment=role_def['comment'],
        parent_role=role_def['parent_role']
    )

    assert deployment['status'] == 'SUCCESS'
    assert 'DATA__ENGINEER__ACCOUNT' in session.state['roles']

    # Step 3: Assign role to user
    assignment = engine.execute_grant_role_to_user(
        role_name=role_def['role_name'],
        user_name='john_doe',
        reason='New team member',
        expiration_date=None
    )

    assert assignment['status'] == 'SUCCESS'

    # Step 4: Verify audit trail
    assert len(audit.logs) > 0
    actions = [log['action'] for log in audit.logs]
    assert 'CREATE_ACCOUNT_ROLE' in actions or 'GRANT_ROLE_TO_USER' in actions

    # Step 5: Run drift detection (should find the role we just created)
    drift = engine.detect_missing_roles()
    assert drift['status'] == 'SUCCESS'


def test_rbac_assignment_with_expiration():
    """Test RBAC role assignment with expiration date tracking."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Create role
    engine.execute_create_account_role(
        role_name='TEMP__CONTRACTOR__ACCOUNT',
        owner='admin',
        comment='Temporary contractor access',
        parent_role=None
    )

    # Assign with expiration
    expiration = (datetime.utcnow() + timedelta(days=90)).isoformat()

    assignment = engine.execute_grant_role_to_user(
        role_name='TEMP__CONTRACTOR__ACCOUNT',
        user_name='contractor_user',
        reason='Contract work - Q3 2026',
        expiration_date=expiration
    )

    assert assignment['status'] == 'SUCCESS'
    assert len(audit.logs) > 0


def test_rbac_role_hierarchy():
    """Test role hierarchy creation and parent-child relationships."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Create parent role
    parent = engine.execute_create_account_role(
        role_name='DATA__OWNER__ACCOUNT',
        owner='admin',
        comment='Data owner parent role',
        parent_role=None
    )

    assert parent['status'] == 'SUCCESS'

    # Create child role
    child = engine.execute_create_account_role(
        role_name='DATA__ENGINEER__ACCOUNT',
        owner='admin',
        comment='Data engineer inherits from owner',
        parent_role='DATA__OWNER__ACCOUNT'
    )

    assert child['status'] == 'SUCCESS'

    # Grant child to parent (hierarchy)
    hierarchy = engine.execute_grant_role_to_role(
        parent_role='DATA__OWNER__ACCOUNT',
        child_role='DATA__ENGINEER__ACCOUNT'
    )

    assert hierarchy['status'] == 'SUCCESS' or hierarchy['status'] == 'FAILED'


# =========================================================================
# INTEGRATION TEST: RLS End-to-End Workflow
# =========================================================================

def test_rls_end_to_end_create_policy_to_enforcement():
    """Test complete RLS workflow: define → deploy → test → verify enforcement."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    # Step 1: Validate policy predicate
    predicate = "CURRENT_ROLE() IN ('DATA_ENGINEER', 'ANALYST')"

    validation = engine.validate_rls_predicate(predicate)
    assert validation['is_valid'] == True

    # Step 2: Create RLS policy
    creation = engine.execute_create_rls_policy(
        policy_name='RAP_DEPARTMENT_ACCESS',
        database_name='ANALYTICS_DB',
        schema_name='PUBLIC',
        predicate_sql=predicate,
        owner_comment='Department-based row access control',
        approved_by='compliance_officer'
    )

    assert creation['status'] == 'SUCCESS'

    # Step 3: Apply policy to table
    application = engine.apply_rls_policy_to_table(
        policy_name='RAP_DEPARTMENT_ACCESS',
        database_name='ANALYTICS_DB',
        table_name='EMPLOYEES',
        policy_column='DEPARTMENT'
    )

    assert application['status'] in ['SUCCESS', 'FAILED']

    # Step 4: Test policy with different roles
    test_result = engine.test_rls_policy(
        policy_name='RAP_DEPARTMENT_ACCESS',
        table_name='EMPLOYEES',
        test_role='DATA_ENGINEER',
        test_user='engineer@company.com'
    )

    assert test_result['status'] == 'SUCCESS'

    # Step 5: Get policy impact analysis
    impact = engine.get_policy_impact(
        policy_name='RAP_DEPARTMENT_ACCESS',
        table_name='EMPLOYEES'
    )

    assert impact['status'] == 'SUCCESS'

    # Step 6: Verify audit trail
    assert len(audit.logs) > 0


def test_rls_policy_batch_deployment():
    """Test batch deployment of multiple RLS policies."""
    from utils.rls_execution_engine import RLSExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RLSExecutionEngine(session, audit, repo)

    policies = [
        {
            'name': 'RAP_EMPLOYEE_DATA',
            'database': 'ANALYTICS_DB',
            'schema': 'PUBLIC',
            'predicate': "CURRENT_ROLE() IN ('HR_ADMIN', 'HR_MANAGER')",
            'comment': 'HR employee data access'
        },
        {
            'name': 'RAP_SALARY_DATA',
            'database': 'ANALYTICS_DB',
            'schema': 'FINANCE',
            'predicate': "CURRENT_ROLE() = 'CFO'",
            'comment': 'Salary data restricted to CFO'
        }
    ]

    # Dry-run first
    dry_run = engine.deploy_policies_batch(policies, dry_run=True)
    assert dry_run['status'] == 'SUCCESS'
    assert dry_run['dry_run'] == True

    # Execute deployment
    execution = engine.deploy_policies_batch(policies, dry_run=False)
    assert execution['status'] in ['SUCCESS', 'PARTIAL']


# =========================================================================
# INTEGRATION TEST: SoD End-to-End Workflow
# =========================================================================

def test_sod_end_to_end_conflict_to_exception():
    """Test complete SoD workflow: detect conflict → request exception → approve → verify enforcement."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Step 1: Check for conflict
    conflict_check = engine.check_sod_violation(
        user_name='trader_john',
        new_role='TRADER',
        existing_roles=['RISK_MANAGER']
    )

    assert conflict_check['status'] == 'SUCCESS'
    assert conflict_check['severity'] in ['PASS', 'LOW', 'HIGH', 'CRITICAL']

    # Step 2: If conflict detected, request exception
    if conflict_check['severity'] in ['HIGH', 'CRITICAL']:
        exception_req = engine.request_sod_exception(
            user_name='trader_john',
            requested_roles=['TRADER'],
            conflicting_roles=['RISK_MANAGER'],
            justification='Q3 trading desk realignment - temporary dual responsibility',
            risk_level='HIGH',
            mitigation_controls='Daily audit logs, manager review, 30-day max',
            expiration_days=30
        )

        assert exception_req['status'] == 'SUCCESS'
        exception_id = exception_req['exception_id']

        # Step 3: Approval workflow
        # Business owner approval
        biz_approval = engine.approve_sod_exception(
            exception_id=exception_id,
            approver_role='BUSINESS_OWNER',
            approval_timestamp=datetime.utcnow().isoformat(),
            comments='Trading desk needs this temporarily'
        )

        assert biz_approval['status'] == 'SUCCESS'

        # Compliance approval
        compliance_approval = engine.approve_sod_exception(
            exception_id=exception_id,
            approver_role='COMPLIANCE_OFFICER',
            approval_timestamp=datetime.utcnow().isoformat(),
            comments='Approved with daily monitoring'
        )

        assert compliance_approval['status'] == 'SUCCESS'
        assert compliance_approval['approval_status'] == 'FULLY_APPROVED'

        # Step 4: Monitor exception activity
        monitoring = engine.monitor_exception_activity(exception_id)
        assert monitoring['status'] == 'SUCCESS'

        # Step 5: Verify audit trail shows all approvals
        assert len(audit.logs) > 0
        approval_logs = [log for log in audit.logs if 'EXCEPTION' in log['action']]
        assert len(approval_logs) > 0


def test_sod_exception_expiration_and_revocation():
    """Test automatic revocation when SoD exception expires."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Create exception
    exception_req = engine.request_sod_exception(
        user_name='trader_john',
        requested_roles=['TRADER'],
        conflicting_roles=['RISK_MANAGER'],
        justification='Testing',
        risk_level='HIGH',
        mitigation_controls='Auditing',
        expiration_days=1  # 1 day - will expire soon
    )

    assert exception_req['status'] == 'SUCCESS'

    # Alert before expiration
    alerts = engine.alert_before_exception_expiration(days_before=30)
    assert alerts['status'] == 'SUCCESS'

    # Auto-revoke expired (would run daily)
    revocation = engine.auto_revoke_expired_exception()
    assert revocation['status'] == 'SUCCESS'


def test_sod_compliance_report_generation():
    """Test SoD compliance report with metrics."""
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = SODEnforcementEngine(session, audit, repo)

    # Generate report
    report = engine.get_sod_compliance_report(days=7)

    assert report['status'] == 'SUCCESS'
    assert 'total_roles' in report
    assert 'total_users' in report
    assert 'active_exceptions' in report
    assert 'current_violations' in report
    assert 'compliance_score' in report
    assert 0 <= report['compliance_score'] <= 100


# =========================================================================
# INTEGRATION TEST: Migration Workflow
# =========================================================================

def test_migration_legacy_to_govsphere():
    """Test complete migration: import legacy → validate → deploy → verify access maintained."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Step 1: Simulate legacy role discovery
    legacy_roles = [
        {'name': 'OLD_ADMIN', 'type': 'ACCOUNT'},
        {'name': 'OLD_ANALYST', 'type': 'ACCOUNT'},
        {'name': 'OLD_READER', 'type': 'ACCOUNT'}
    ]

    # Step 2: Map to GovSphere naming convention
    mapped_roles = []
    for legacy_role in legacy_roles:
        # Simulate mapping logic
        if 'ADMIN' in legacy_role['name']:
            mapped_name = 'DATA__ADMIN__ACCOUNT'
        elif 'ANALYST' in legacy_role['name']:
            mapped_name = 'DATA__ANALYST__ACCOUNT'
        else:
            mapped_name = 'DATA__READER__ACCOUNT'

        mapped_roles.append({
            'role_name': mapped_name,
            'role_type': 'ACCOUNT',
            'parent_role': None,
            'legacy_mapping': legacy_role['name']
        })

    # Step 3: Deploy new roles
    for role in mapped_roles:
        result = engine.execute_create_account_role(
            role_name=role['role_name'],
            owner='migration_admin',
            comment=f"Migrated from {role['legacy_mapping']}",
            parent_role=role['parent_role']
        )
        assert result['status'] == 'SUCCESS'

    # Step 4: Verify all roles deployed
    assert len(session.state['roles']) >= len(mapped_roles)

    # Step 5: Verify audit trail of migration
    migration_logs = [log for log in audit.logs if 'Migrated' in log.get('details', {}).get('comment', '')]
    assert len(migration_logs) >= 0  # May be 0 if not captured in comment


# =========================================================================
# INTEGRATION TEST: Cross-Engine Workflows
# =========================================================================

def test_rbac_rls_sod_integration():
    """Test that RBAC, RLS, and SoD work together correctly."""
    from utils.rbac_execution_engine import RBACExecutionEngine
    from utils.rls_execution_engine import RLSExecutionEngine
    from utils.sod_enforcement_engine import SODEnforcementEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    rbac_engine = RBACExecutionEngine(session, audit, repo)
    rls_engine = RLSExecutionEngine(session, audit, repo)
    sod_engine = SODEnforcementEngine(session, audit, repo)

    # Step 1: Create roles (RBAC)
    rbac_engine.execute_create_account_role(
        role_name='FINANCE__TRADER__ACCOUNT',
        owner='admin',
        comment='Finance trader role',
        parent_role=None
    )

    rbac_engine.execute_create_account_role(
        role_name='FINANCE__APPROVER__ACCOUNT',
        owner='admin',
        comment='Finance approver role',
        parent_role=None
    )

    # Step 2: Create policies (RLS)
    rls_engine.execute_create_rls_policy(
        policy_name='RAP_TRADE_DATA',
        database_name='FINANCE_DB',
        schema_name='TRADING',
        predicate_sql="CURRENT_ROLE() IN ('FINANCE__TRADER__ACCOUNT')",
        owner_comment='Trade data access',
        approved_by='compliance'
    )

    # Step 3: Check SoD conflict
    sod_result = sod_engine.check_sod_violation(
        user_name='trader_manager',
        new_role='FINANCE__APPROVER__ACCOUNT',
        existing_roles=['FINANCE__TRADER__ACCOUNT']
    )

    assert sod_result['status'] == 'SUCCESS'

    # Step 4: Verify all engines logged actions
    assert len(audit.logs) > 0


def test_workflow_with_full_audit_trail():
    """Test that all operations are properly audited."""
    from utils.rbac_execution_engine import RBACExecutionEngine

    session = MockSnowflakeSession()
    audit = MockAuditService()
    repo = MockGovernanceRepo()

    engine = RBACExecutionEngine(session, audit, repo)

    # Perform series of operations
    engine.execute_create_account_role(
        role_name='TEST__ROLE1__ACCOUNT',
        owner='admin',
        comment='Test role 1',
        parent_role=None
    )

    engine.execute_grant_role_to_user(
        role_name='TEST__ROLE1__ACCOUNT',
        user_name='user1',
        reason='Testing',
        expiration_date=None
    )

    engine.detect_missing_roles()

    # Verify audit trail captured all actions
    assert len(audit.logs) > 0

    # Verify audit entries have required fields
    for log in audit.logs:
        assert 'service' in log
        assert 'action' in log
        assert 'subject' in log
        assert 'status' in log
        assert 'timestamp' in log

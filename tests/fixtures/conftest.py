"""Pytest configuration and shared fixtures for all tests."""

import pytest
from tests.fixtures.builders import (
    RLSPolicyBuilder,
    CLSPolicyBuilder,
    RBACRoleBuilder,
    SoDConstraintBuilder,
)
from tests.mocks.mock_loggers import MockAuditLogger, MockDatabaseAuditLogger
from tests.mocks.mock_repositories import (
    MockRLSPolicyRepository,
    MockRLSAssignmentRepository,
    MockRBACRoleRepository,
    MockRBACRoleBindingRepository,
    MockSoDConstraintRepository,
    MockUserRepository,
)
from tests.mocks.mock_validators import (
    MockRLSValidator,
    MockRBACValidator,
    MockSoDValidator,
    MockCLSValidator,
)


# =========================================================================
# BUILDERS
# =========================================================================

@pytest.fixture
def rls_policy_builder() -> RLSPolicyBuilder:
    """Provide RLS policy builder."""
    return RLSPolicyBuilder()


@pytest.fixture
def cls_policy_builder() -> CLSPolicyBuilder:
    """Provide CLS policy builder."""
    return CLSPolicyBuilder()


@pytest.fixture
def rbac_role_builder() -> RBACRoleBuilder:
    """Provide RBAC role builder."""
    return RBACRoleBuilder()


@pytest.fixture
def sod_constraint_builder() -> SoDConstraintBuilder:
    """Provide SoD constraint builder."""
    return SoDConstraintBuilder()


# =========================================================================
# LOGGERS
# =========================================================================

@pytest.fixture
def audit_logger():
    """Provide mock audit logger."""
    return MockAuditLogger()


@pytest.fixture
def database_audit_logger():
    """Provide mock database audit logger."""
    return MockDatabaseAuditLogger(workspace_id=1)


# =========================================================================
# REPOSITORIES - RLS
# =========================================================================

@pytest.fixture
def rls_policy_repo():
    """Provide mock RLS policy repository."""
    return MockRLSPolicyRepository()


@pytest.fixture
def rls_assignment_repo():
    """Provide mock RLS assignment repository."""
    return MockRLSAssignmentRepository()


# =========================================================================
# REPOSITORIES - RBAC
# =========================================================================

@pytest.fixture
def rbac_role_repo():
    """Provide mock RBAC role repository."""
    return MockRBACRoleRepository()


@pytest.fixture
def rbac_binding_repo():
    """Provide mock RBAC role binding repository."""
    return MockRBACRoleBindingRepository()


# =========================================================================
# REPOSITORIES - SOD
# =========================================================================

@pytest.fixture
def sod_constraint_repo():
    """Provide mock SoD constraint repository."""
    return MockSoDConstraintRepository()


# =========================================================================
# REPOSITORIES - USER
# =========================================================================

@pytest.fixture
def user_repo():
    """Provide mock user repository."""
    return MockUserRepository()


# =========================================================================
# VALIDATORS - RLS
# =========================================================================

@pytest.fixture
def rls_validator():
    """Provide mock RLS validator."""
    return MockRLSValidator(should_pass=True)


# =========================================================================
# VALIDATORS - RBAC
# =========================================================================

@pytest.fixture
def rbac_validator():
    """Provide mock RBAC validator."""
    return MockRBACValidator(should_pass=True)


# =========================================================================
# VALIDATORS - SOD
# =========================================================================

@pytest.fixture
def sod_validator():
    """Provide mock SoD validator."""
    return MockSoDValidator(should_pass=True)


# =========================================================================
# VALIDATORS - CLS
# =========================================================================

@pytest.fixture
def cls_validator():
    """Provide mock CLS validator."""
    return MockCLSValidator(should_pass=True)


# =========================================================================
# CLEANUP FIXTURES
# =========================================================================

@pytest.fixture(autouse=True)
def cleanup_mocks(
    audit_logger,
    rls_policy_repo,
    rls_assignment_repo,
    rbac_role_repo,
    rbac_binding_repo,
    sod_constraint_repo,
    user_repo,
):
    """Auto-cleanup all mocks after each test."""
    yield
    # Cleanup after test
    audit_logger.reset()
    rls_policy_repo.reset()
    rls_assignment_repo.reset()
    rbac_role_repo.reset()
    rbac_binding_repo.reset()
    sod_constraint_repo.reset()
    user_repo.reset()

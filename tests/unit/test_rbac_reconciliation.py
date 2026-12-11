"""Reconciliation compares provider role identifiers case-insensitively."""

import asyncio

from src.api.v1.rbac import get_reconciliation_drift
from src.domain.rbac.contracts import RoleDefinitionDTO


class Node:
    """Node class for building a mock hierarchy tree"""
    def __init__(self, role_name: str) -> None:
        """Initialize a node with a role name and an empty list of children."""
        self.role_name = role_name
        self.children = []


class HierarchyStub:
    """Stub hierarchy service for testing reconciliation drift"""
    def build_hierarchy_tree(self, rbac_source: str):
        """Return a mock hierarchy tree for testing reconciliation drift."""
        assert rbac_source == "SNOWFLAKE"
        return [Node("DATA__ANALYST")]


class RoleRepositoryStub:
    """Stub role repository for testing reconciliation drift"""
    def find_all(self):
        """Return a mock list of role definitions for testing reconciliation drift."""
        return [RoleDefinitionDTO(role_name="data__analyst", role_scope="ACCOUNT")]


class RbacServiceStub:
    """Stub RBAC service for testing reconciliation drift"""
    role_repo = RoleRepositoryStub()


def test_role_casing_does_not_create_drift():
    """Test that role casing differences do not create reconciliation drift."""
    response = asyncio.run(get_reconciliation_drift(HierarchyStub(), RbacServiceStub()))

    assert response.drift_count == 0
    assert response.health_score == 100.0

"""Reconciliation compares provider role identifiers case-insensitively."""

import asyncio

from src.api.v1.rbac import get_reconciliation_drift
from src.domain.rbac.contracts import RoleDefinitionDTO


class Node:
    def __init__(self, role_name: str) -> None:
        self.role_name = role_name
        self.children = []


class HierarchyStub:
    def build_hierarchy_tree(self, rbac_source: str):
        assert rbac_source == "SNOWFLAKE"
        return [Node("DATA__ANALYST")]


class RoleRepositoryStub:
    def find_all(self):
        return [RoleDefinitionDTO(role_name="data__analyst", role_scope="ACCOUNT")]


class RbacServiceStub:
    role_repo = RoleRepositoryStub()


def test_role_casing_does_not_create_drift():
    response = asyncio.run(get_reconciliation_drift(HierarchyStub(), RbacServiceStub()))

    assert response.drift_count == 0
    assert response.health_score == 100.0

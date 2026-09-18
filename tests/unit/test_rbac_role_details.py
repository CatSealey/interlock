"""Role details endpoint aggregates the managed record and grant relationships."""

import asyncio

from src.api.v1.rbac import get_role_details
from src.domain.core.contracts import Result
from src.domain.rbac.contracts import RoleBindingDTO, RoleDefinitionDTO


class RoleServiceStub:
    """Stub role service for testing role details aggregation."""
    def __init__(self) -> None:
        """Initialize a mock role definition for testing."""
        self.role = RoleDefinitionDTO(
            role_name="DATA_ENGINEER",
            role_scope="ACCOUNT",
            business_owner="owner@example.com",
        )

    def get_role(self, role_name: str):
        """Return a mock role definition for the specified role name."""
        return Result.ok(self.role if role_name == self.role.role_name else None)

    def get_role_bindings(self, role_name: str):
        """Return a mock list of role bindings for the specified role."""
        return Result.ok([
            RoleBindingDTO(
                role_name=role_name,
                grantee_type="USER",
                grantee_name="analyst@example.com",
                expiration_date="2026-09-01T00:00:00Z",
            )
        ])


class RoleGrantsStub:
    """Stub role grants service for testing role details aggregation."""
    def get_role_grants(self, role_name: str):
        """Return a mock grant summary for the specified role."""
        del role_name
        grant_summary = type(
            "GrantSummary",
            (),
            {"parents": ["DATA_PLATFORM_OWNER"], "children": ["DB_SALES__WRITER"]},
        )()
        return Result.ok(grant_summary)


def test_role_details_aggregates_role_relationships_and_bindings():
    """Test that the role details endpoint aggregates role relationships and bindings correctly."""
    response = asyncio.run(get_role_details("DATA_ENGINEER", RoleServiceStub(), RoleGrantsStub()))

    assert response.role.role_name == "DATA_ENGINEER"
    assert response.parent_roles == ["DATA_PLATFORM_OWNER"]
    assert response.child_roles == ["DB_SALES__WRITER"]
    assert response.active_users_count == 1
    assert response.has_expiring_grants
    assert response.compliance_status == "MANAGED"
    assert response.last_query_execution is not None

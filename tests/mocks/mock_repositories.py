"""Mock repository implementations for testing."""

from typing import Any

from tests.mocks.base_mock import BaseMock


class MockRepository(BaseMock):
    """Base repository mock with common CRUD operations.

    Mirrors the real repository contracts, which are all `save(entity)`. The
    storage key is derived from the entity so that find_by_id/delete — which the
    services call with a business identifier — resolve to the same record.
    """

    #: Entity attributes to use as the storage key, in order of preference.
    KEY_ATTRS: tuple = ("id",)

    def __init__(self) -> None:
        super().__init__()
        self.data: dict[str, Any] = {}

    def _key_for(self, entity: Any) -> str:
        for attr in self.KEY_ATTRS:
            value = getattr(entity, attr, None)
            if value:
                return str(value)
        raise AttributeError(
            f"{type(self).__name__} cannot key {type(entity).__name__}: "
            f"none of {self.KEY_ATTRS} are set"
        )

    def save(self, entity: Any) -> Any:
        """Persist an entity, keyed by its business identifier."""
        key = self._key_for(entity)
        self.record_call("save", key)
        self.data[key] = entity
        return entity

    def find_by_id(self, key: str) -> Any | None:
        """Find object by ID/key."""
        self.record_call("find_by_id", key)
        return self.data.get(key)

    def find_all(self) -> list[Any]:
        """Get all objects."""
        self.record_call("find_all")
        return list(self.data.values())

    def delete(self, key: str) -> bool:
        """Delete object by ID/key."""
        self.record_call("delete", key)
        if key in self.data:
            del self.data[key]
            return True
        return False

    def exists(self, key: str) -> bool:
        """Check if object exists."""
        self.record_call("exists", key)
        return key in self.data

    def reset(self) -> None:
        """Reset mock state."""
        super().reset()
        self.data.clear()


class MockRLSPolicyRepository(MockRepository):
    """Mock RLS policy repository."""

    KEY_ATTRS = ("policy_name",)

    def find_by_table(self, table_name: str) -> list[Any]:
        """Find policies by table name."""
        self.record_call("find_by_table", table_name)
        return [
            p for p in self.data.values() if hasattr(p, "table_name") and p.table_name == table_name
        ]


class MockRLSAssignmentRepository(MockRepository):
    """Mock RLS assignment repository."""

    KEY_ATTRS = ("assignment_id",)

    def find_by_policy(self, policy_name: str) -> list[Any]:
        """Find assignments by policy name."""
        self.record_call("find_by_policy", policy_name)
        return [
            a
            for a in self.data.values()
            if hasattr(a, "policy_name") and a.policy_name == policy_name
        ]

    def find_by_grantee(self, grantee_name: str) -> list[Any]:
        """Find assignments by grantee name."""
        self.record_call("find_by_grantee", grantee_name)
        return [
            a
            for a in self.data.values()
            if hasattr(a, "grantee_name") and a.grantee_name == grantee_name
        ]


class MockRBACRoleRepository(MockRepository):
    """Mock RBAC role repository."""

    KEY_ATTRS = ("role_name",)

    def find_by_scope(self, scope: str) -> list[Any]:
        """Find roles by scope."""
        self.record_call("find_by_scope", scope)
        return [r for r in self.data.values() if hasattr(r, "role_scope") and r.role_scope == scope]


class MockRBACRoleBindingRepository(MockRepository):
    """Mock RBAC role binding repository."""

    KEY_ATTRS = ("binding_id", "role_name")

    def find_by_role(self, role_name: str) -> list[Any]:
        """Find bindings by role name."""
        self.record_call("find_by_role", role_name)
        return [
            b for b in self.data.values() if hasattr(b, "role_name") and b.role_name == role_name
        ]

    def find_by_grantee(self, grantee_name: str) -> list[Any]:
        """Find bindings by grantee name."""
        self.record_call("find_by_grantee", grantee_name)
        return [
            b
            for b in self.data.values()
            if hasattr(b, "grantee_name") and b.grantee_name == grantee_name
        ]


class MockSoDConstraintRepository(MockRepository):
    """Mock SoD constraint repository."""

    KEY_ATTRS = ("constraint_name",)

    def find_by_type(self, constraint_type: str) -> list[Any]:
        """Find constraints by type."""
        self.record_call("find_by_type", constraint_type)
        return [
            c
            for c in self.data.values()
            if hasattr(c, "constraint_type") and c.constraint_type == constraint_type
        ]


class MockUserRepository(MockRepository):
    """Mock user repository."""

    KEY_ATTRS = ("user_name",)

    def find_by_email(self, email: str) -> Any | None:
        """Find user by email."""
        self.record_call("find_by_email", email)
        for user in self.data.values():
            if hasattr(user, "email") and user.email == email:
                return user
        return None

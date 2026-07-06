"""Mock repository implementations for testing."""

from typing import Any, Dict, List, Optional
from tests.mocks.base_mock import BaseMock


class MockRepository(BaseMock):
    """Base repository mock with common CRUD operations."""

    def __init__(self) -> None:
        super().__init__()
        self.data: Dict[str, Any] = {}

    def save(self, key: str, obj: Any) -> Any:
        """Save object by key."""
        self.record_call("save", key)
        self.data[key] = obj
        return obj

    def find_by_id(self, key: str) -> Optional[Any]:
        """Find object by ID/key."""
        self.record_call("find_by_id", key)
        return self.data.get(key)

    def find_all(self) -> List[Any]:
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

    def find_by_table(self, table_name: str) -> List[Any]:
        """Find policies by table name."""
        self.record_call("find_by_table", table_name)
        return [p for p in self.data.values() if hasattr(p, "table_name") and p.table_name == table_name]


class MockRLSAssignmentRepository(MockRepository):
    """Mock RLS assignment repository."""

    def find_by_policy(self, policy_name: str) -> List[Any]:
        """Find assignments by policy name."""
        self.record_call("find_by_policy", policy_name)
        return [a for a in self.data.values() if hasattr(a, "policy_name") and a.policy_name == policy_name]

    def find_by_grantee(self, grantee_name: str) -> List[Any]:
        """Find assignments by grantee name."""
        self.record_call("find_by_grantee", grantee_name)
        return [a for a in self.data.values() if hasattr(a, "grantee_name") and a.grantee_name == grantee_name]


class MockRBACRoleRepository(MockRepository):
    """Mock RBAC role repository."""

    def find_by_scope(self, scope: str) -> List[Any]:
        """Find roles by scope."""
        self.record_call("find_by_scope", scope)
        return [r for r in self.data.values() if hasattr(r, "role_scope") and r.role_scope == scope]


class MockRBACRoleBindingRepository(MockRepository):
    """Mock RBAC role binding repository."""

    def find_by_role(self, role_name: str) -> List[Any]:
        """Find bindings by role name."""
        self.record_call("find_by_role", role_name)
        return [b for b in self.data.values() if hasattr(b, "role_name") and b.role_name == role_name]

    def find_by_grantee(self, grantee_name: str) -> List[Any]:
        """Find bindings by grantee name."""
        self.record_call("find_by_grantee", grantee_name)
        return [b for b in self.data.values() if hasattr(b, "grantee_name") and b.grantee_name == grantee_name]


class MockSoDConstraintRepository(MockRepository):
    """Mock SoD constraint repository."""

    def find_by_type(self, constraint_type: str) -> List[Any]:
        """Find constraints by type."""
        self.record_call("find_by_type", constraint_type)
        return [c for c in self.data.values() if hasattr(c, "constraint_type") and c.constraint_type == constraint_type]


class MockUserRepository(MockRepository):
    """Mock user repository."""

    def find_by_email(self, email: str) -> Optional[Any]:
        """Find user by email."""
        self.record_call("find_by_email", email)
        for user in self.data.values():
            if hasattr(user, "email") and user.email == email:
                return user
        return None

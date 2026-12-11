"""Builder pattern for creating test objects - follows SOLID principles."""

from datetime import UTC, datetime
from typing import Any

from src.domain.rbac.models import RoleDefinition, RoleScope
from src.domain.rls.models import RLSPolicyDefinition
from src.domain.sod.models import SoDConstraintDefinition


class RLSPolicyBuilder:
    """Builder pattern for creating RLS policies in tests."""

    def __init__(self) -> None:
        self.policy_name = "TEST_POLICY"
        self.table_name = "TEST_TABLE"
        self.policy_type = "ROW_ACCESS"
        self.expression = "true"
        self.database_name = None
        self.schema_name = None
        self.columns_affected = None
        self.description = None
        self.is_enabled = True
        self.roles = []
        self.column_filters = []
        self.workflow_state = "DRAFT"
        self.approval_comment = None
        self.approved_by = None
        self.approved_at = None
        self.created_by = "test_user"
        self.created_at = datetime.now(UTC)

    def with_policy_name(self, name: str) -> "RLSPolicyBuilder":
        """Sets the policy name and returns the builder."""
        self.policy_name = name
        return self

    def with_table_name(self, table: str) -> "RLSPolicyBuilder":
        """Sets the target table name and returns the builder."""
        self.table_name = table
        return self

    def with_policy_type(self, ptype: str) -> "RLSPolicyBuilder":
        """Sets the policy type (e.g. ROW_ACCESS) and returns the builder."""
        self.policy_type = ptype
        return self

    def with_expression(self, expr: str) -> "RLSPolicyBuilder":
        """Sets the policy filter expression and returns the builder."""
        self.expression = expr
        return self

    def with_schema_name(self, schema: str) -> "RLSPolicyBuilder":
        """Sets the schema name and returns the builder."""
        self.schema_name = schema
        return self

    def with_database_name(self, db: str) -> "RLSPolicyBuilder":
        """Sets the database name and returns the builder."""
        self.database_name = db
        return self

    def with_columns_affected(self, *columns: Any) -> "RLSPolicyBuilder":
        """Sets the affected columns from the arguments (empty list if none)."""
        self.columns_affected = list(columns) if columns else []
        return self

    def with_description(self, desc: str) -> "RLSPolicyBuilder":
        """Sets the free-text description and returns the builder."""
        self.description = desc
        return self

    def with_enabled(self, enabled: bool) -> "RLSPolicyBuilder":
        """Sets whether the object is enabled and returns the builder."""
        self.is_enabled = enabled
        return self

    def with_roles(self, *roles: Any) -> "RLSPolicyBuilder":
        """Sets the roles from the arguments (empty list if none)."""
        self.roles = list(roles) if roles else []
        return self

    def with_column_filters(self, *filters: Any) -> "RLSPolicyBuilder":
        """Sets the column filters from the arguments (empty list if none)."""
        self.column_filters = list(filters) if filters else []
        return self

    def with_workflow_state(self, state: str) -> "RLSPolicyBuilder":
        """Sets the workflow state and returns the builder."""
        self.workflow_state = state
        return self

    def with_approval(self, approved_by: str, comment: str | None = None) -> "RLSPolicyBuilder":
        """Records the approver and comment, marks it ACTIVE with a timestamp."""
        self.approved_by = approved_by
        self.approval_comment = comment
        self.workflow_state = "ACTIVE"
        self.approved_at = datetime.now(UTC)
        return self

    def build(self) -> Any:
        """Build the RLS policy."""
        return RLSPolicyDefinition(
            policy_name=self.policy_name,
            table_name=self.table_name,
            policy_type=self.policy_type,
            expression=self.expression,
            database_name=self.database_name,
            schema_name=self.schema_name,
            columns_affected=self.columns_affected,
            description=self.description,
            is_enabled=self.is_enabled,
            created_by=self.created_by,
            created_at=self.created_at,
        )


class CLSPolicyBuilder:
    """Builder pattern for creating CLS policies in tests."""

    def __init__(self) -> None:
        self.policy_id = "cls_test_123"
        self.table_name = "TEST_TABLE"
        self.policy_name = "TEST_CLS_POLICY"
        self.description = None
        self.columns = []
        self.masking_rules = []
        self.permissions = []
        self.is_enabled = True
        self.workflow_state = "DRAFT"
        self.approval_comment = None
        self.approved_by = None
        self.approved_at = None
        self.created_by = "test_user"
        self.created_at = datetime.now(UTC)

    def with_table_name(self, table: str) -> "CLSPolicyBuilder":
        """Sets the target table name and returns the builder."""
        self.table_name = table
        return self

    def with_policy_name(self, name: str) -> "CLSPolicyBuilder":
        """Sets the policy name and returns the builder."""
        self.policy_name = name
        return self

    def with_description(self, desc: str) -> "CLSPolicyBuilder":
        """Sets the free-text description and returns the builder."""
        self.description = desc
        return self

    def with_columns(self, *columns: Any) -> "CLSPolicyBuilder":
        """Sets the covered columns from the arguments (empty list if none)."""
        self.columns = list(columns) if columns else []
        return self

    def with_masking_rules(self, *rules: Any) -> "CLSPolicyBuilder":
        """Sets the masking rules from the arguments (empty list if none)."""
        self.masking_rules = list(rules) if rules else []
        return self

    def with_permissions(self, *permissions: Any) -> "CLSPolicyBuilder":
        """Sets the permissions from the arguments (empty list if none)."""
        self.permissions = list(permissions) if permissions else []
        return self

    def with_enabled(self, enabled: bool) -> "CLSPolicyBuilder":
        """Sets whether the object is enabled and returns the builder."""
        self.is_enabled = enabled
        return self

    def with_workflow_state(self, state: str) -> "CLSPolicyBuilder":
        """Sets the workflow state and returns the builder."""
        self.workflow_state = state
        return self

    def with_approval(self, approved_by: str, comment: str | None = None) -> "CLSPolicyBuilder":
        """Records the approver and comment, marks it ACTIVE with a timestamp."""
        self.approved_by = approved_by
        self.approval_comment = comment
        self.workflow_state = "ACTIVE"
        self.approved_at = datetime.now(UTC)
        return self

    def build(self) -> Any:
        """Build the CLS policy as a dictionary."""
        return {
            "policy_id": self.policy_id,
            "table_name": self.table_name,
            "policy_name": self.policy_name,
            "description": self.description,
            "columns": self.columns,
            "masking_rules": self.masking_rules,
            "permissions": self.permissions,
            "is_enabled": self.is_enabled,
            "workflow_state": self.workflow_state,
            "approval_comment": self.approval_comment,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at,
            "created_by": self.created_by,
            "created_at": self.created_at,
        }


class RBACRoleBuilder:
    """Builder pattern for creating RBAC roles in tests."""

    def __init__(self) -> None:
        self.role_name = "TEST__ROLE"
        self.role_scope = "ACCOUNT"
        self.access_level = "READER"
        self.is_bespoke = False
        self.database_name = None
        self.business_owner = None
        self.is_protected = False

    def with_role_name(self, name: str) -> "RBACRoleBuilder":
        """Sets the role name and returns the builder."""
        self.role_name = name
        return self

    def with_scope(self, scope: str) -> "RBACRoleBuilder":
        """Sets the role scope (e.g. ACCOUNT) and returns the builder."""
        self.role_scope = scope
        return self

    def with_access_level(self, level: str) -> "RBACRoleBuilder":
        """Sets the access level (e.g. READER) and returns the builder."""
        self.access_level = level
        return self

    def with_database_name(self, db: str) -> "RBACRoleBuilder":
        """Sets the database name and returns the builder."""
        self.database_name = db
        return self

    def with_business_owner(self, owner: str) -> "RBACRoleBuilder":
        """Sets the business owner and flags the role as bespoke."""
        self.business_owner = owner
        self.is_bespoke = True
        return self

    def with_bespoke(self, is_bespoke: bool) -> "RBACRoleBuilder":
        """Sets whether the role is bespoke and returns the builder."""
        self.is_bespoke = is_bespoke
        return self

    def build(self) -> Any:
        """Build the RBAC role."""
        return RoleDefinition(
            role_name=self.role_name,
            role_scope=RoleScope(self.role_scope),
            access_level=self.access_level,
            is_bespoke=self.is_bespoke,
            database_name=self.database_name,
            business_owner=self.business_owner,
        )


class SoDConstraintBuilder:
    """Builder pattern for creating SoD constraints in tests."""

    def __init__(self) -> None:
        self.constraint_name = "TEST_CONSTRAINT"
        self.constraint_type = "MUTUAL_EXCLUSION"
        self.role_or_function_a = "ROLE_A"
        self.role_or_function_b = "ROLE_B"
        self.description = None
        self.severity = "MEDIUM"
        self.enforced_on = None
        self.is_enabled = True

    def with_constraint_name(self, name: str) -> "SoDConstraintBuilder":
        """Sets the constraint name and returns the builder."""
        self.constraint_name = name
        return self

    def with_constraint_type(self, ctype: str) -> "SoDConstraintBuilder":
        """Sets the constraint type and returns the builder."""
        self.constraint_type = ctype
        return self

    def with_roles(self, role_a: str, role_b: str) -> "SoDConstraintBuilder":
        """Sets the two conflicting roles/functions and returns the builder."""
        self.role_or_function_a = role_a
        self.role_or_function_b = role_b
        return self

    def with_description(self, desc: str) -> "SoDConstraintBuilder":
        """Sets the description and returns the builder."""
        self.description = desc
        return self

    def with_severity(self, severity: str) -> "SoDConstraintBuilder":
        """Sets the severity and returns the builder."""
        self.severity = severity
        return self

    def with_enforced_on(self, enforced_on: str) -> "SoDConstraintBuilder":
        """Sets the enforcement target and returns the builder."""
        self.enforced_on = enforced_on
        return self

    def with_enabled(self, enabled: bool) -> "SoDConstraintBuilder":
        """Sets whether the constraint is enabled and returns the builder."""
        self.is_enabled = enabled
        return self

    def build(self) -> Any:
        """Build the SoD constraint."""
        return SoDConstraintDefinition(
            constraint_name=self.constraint_name,
            constraint_type=self.constraint_type,
            role_or_function_a=self.role_or_function_a,
            role_or_function_b=self.role_or_function_b,
            description=self.description,
            severity=self.severity,
            is_enabled=self.is_enabled,
            enforced_on=self.enforced_on,
        )

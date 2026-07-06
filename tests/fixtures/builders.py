"""Builder pattern for creating test objects - follows SOLID principles."""

from datetime import datetime
from typing import List, Optional, Dict


class RLSPolicyBuilder:
    """Builder pattern for creating RLS policies in tests."""

    def __init__(self):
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
        self.created_at = datetime.utcnow()

    def with_policy_name(self, name: str):
        self.policy_name = name
        return self

    def with_table_name(self, table: str):
        self.table_name = table
        return self

    def with_policy_type(self, ptype: str):
        self.policy_type = ptype
        return self

    def with_expression(self, expr: str):
        self.expression = expr
        return self

    def with_schema_name(self, schema: str):
        self.schema_name = schema
        return self

    def with_database_name(self, db: str):
        self.database_name = db
        return self

    def with_columns_affected(self, *columns):
        self.columns_affected = list(columns) if columns else []
        return self

    def with_description(self, desc: str):
        self.description = desc
        return self

    def with_enabled(self, enabled: bool):
        self.is_enabled = enabled
        return self

    def with_roles(self, *roles):
        self.roles = list(roles) if roles else []
        return self

    def with_column_filters(self, *filters):
        self.column_filters = list(filters) if filters else []
        return self

    def with_workflow_state(self, state: str):
        self.workflow_state = state
        return self

    def with_approval(self, approved_by: str, comment: str = None):
        self.approved_by = approved_by
        self.approval_comment = comment
        self.workflow_state = "ACTIVE"
        self.approved_at = datetime.utcnow()
        return self

    def build(self):
        """Build the RLS policy."""
        from src.domain.rls.models import RLSPolicyDefinition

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
            roles=self.roles,
            column_filters=self.column_filters,
            workflow_state=self.workflow_state,
            approval_comment=self.approval_comment,
            approved_by=self.approved_by,
            approved_at=self.approved_at,
            created_by=self.created_by,
            created_at=self.created_at,
        )


class CLSPolicyBuilder:
    """Builder pattern for creating CLS policies in tests."""

    def __init__(self):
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
        self.created_at = datetime.utcnow()

    def with_table_name(self, table: str):
        self.table_name = table
        return self

    def with_policy_name(self, name: str):
        self.policy_name = name
        return self

    def with_description(self, desc: str):
        self.description = desc
        return self

    def with_columns(self, *columns):
        self.columns = list(columns) if columns else []
        return self

    def with_masking_rules(self, *rules):
        self.masking_rules = list(rules) if rules else []
        return self

    def with_permissions(self, *permissions):
        self.permissions = list(permissions) if permissions else []
        return self

    def with_enabled(self, enabled: bool):
        self.is_enabled = enabled
        return self

    def with_workflow_state(self, state: str):
        self.workflow_state = state
        return self

    def with_approval(self, approved_by: str, comment: str = None):
        self.approved_by = approved_by
        self.approval_comment = comment
        self.workflow_state = "ACTIVE"
        self.approved_at = datetime.utcnow()
        return self

    def build(self):
        """Build the CLS policy."""
        from src.domain.column_level_security.models import CLSPolicy

        return CLSPolicy(
            policy_id=self.policy_id,
            table_name=self.table_name,
            policy_name=self.policy_name,
            description=self.description,
            columns=self.columns,
            masking_rules=self.masking_rules,
            permissions=self.permissions,
            is_enabled=self.is_enabled,
            workflow_state=self.workflow_state,
            approval_comment=self.approval_comment,
            approved_by=self.approved_by,
            approved_at=self.approved_at,
            created_by=self.created_by,
            created_at=self.created_at,
        )


class RBACRoleBuilder:
    """Builder pattern for creating RBAC roles in tests."""

    def __init__(self):
        self.role_name = "TEST__ROLE"
        self.role_scope = "ACCOUNT"
        self.access_level = "READER"
        self.is_bespoke = False
        self.database_name = None
        self.business_owner = None
        self.is_protected = False

    def with_role_name(self, name: str):
        self.role_name = name
        return self

    def with_scope(self, scope: str):
        self.role_scope = scope
        return self

    def with_access_level(self, level: str):
        self.access_level = level
        return self

    def with_database_name(self, db: str):
        self.database_name = db
        return self

    def with_business_owner(self, owner: str):
        self.business_owner = owner
        self.is_bespoke = True
        return self

    def with_bespoke(self, is_bespoke: bool):
        self.is_bespoke = is_bespoke
        return self

    def build(self):
        """Build the RBAC role."""
        from src.domain.rbac.models import RoleDefinition

        return RoleDefinition(
            role_name=self.role_name,
            role_scope=self.role_scope,
            access_level=self.access_level,
            is_bespoke=self.is_bespoke,
            database_name=self.database_name,
            business_owner=self.business_owner,
        )


class SoDConstraintBuilder:
    """Builder pattern for creating SoD constraints in tests."""

    def __init__(self):
        self.constraint_name = "TEST_CONSTRAINT"
        self.constraint_type = "MUTUAL_EXCLUSION"
        self.role_or_function_a = "ROLE_A"
        self.role_or_function_b = "ROLE_B"
        self.description = None
        self.severity = "MEDIUM"
        self.enforced_on = None
        self.is_enabled = True

    def with_constraint_name(self, name: str):
        self.constraint_name = name
        return self

    def with_constraint_type(self, ctype: str):
        self.constraint_type = ctype
        return self

    def with_roles(self, role_a: str, role_b: str):
        self.role_or_function_a = role_a
        self.role_or_function_b = role_b
        return self

    def with_description(self, desc: str):
        self.description = desc
        return self

    def with_severity(self, severity: str):
        self.severity = severity
        return self

    def with_enforced_on(self, enforced_on: str):
        self.enforced_on = enforced_on
        return self

    def with_enabled(self, enabled: bool):
        self.is_enabled = enabled
        return self

    def build(self):
        """Build the SoD constraint."""
        from src.domain.sod.models import SoDConstraintDefinition

        return SoDConstraintDefinition(
            constraint_name=self.constraint_name,
            constraint_type=self.constraint_type,
            role_or_function_a=self.role_or_function_a,
            role_or_function_b=self.role_or_function_b,
            description=self.description,
            severity=self.severity,
            enforced_on=self.enforced_on,
        )

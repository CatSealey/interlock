"""Column-Level Security (CLS) Service - Orchestrates CLS workflows."""

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from src.domain.column_level_security.contracts import (
    CLSExecutionGateway,
    CLSPolicyRepository,
)
from src.domain.column_level_security.masking_sql import (
    UnsupportedMaskingStrategyError,
    build_masking_expression,
)
from src.domain.column_level_security.models import (
    CLSColumnDefinition,
    CLSColumnPermission,
    CLSMaskingRule,
    CLSPolicy,
    ColumnPermissionType,
    MaskingStrategy,
    SensitivityLevel,
)
from src.domain.core.contracts import AuditLogger, Result
from src.domain.core.exceptions import AppError

#: Distinguishes "argument omitted" from "explicitly set to None", so callers
#: can clear an optional value rather than only replace it.
_UNSET: Any = object()


class CLSService:
    """Service orchestrating Column-Level Security workflows."""

    def __init__(
            self,
            audit_logger: AuditLogger,
            validator: Any,
            policy_repository: CLSPolicyRepository | None = None,
            execution_gateway: CLSExecutionGateway | None = None,
        ) -> None:
        """Initialize CLS service.

        Args:
            audit_logger: Logger for audit trails
            validator: CLS validator
            policy_repository: Governance-record persistence
            execution_gateway: Optional: deploys masking rules to the real
                provider on create. Without it (unsupported provider, no
                client configured) create_masking_rule still works, saving
                the governance record alone.
        """
        self.audit_logger = audit_logger
        self.validator = validator
        self.policy_repository = policy_repository
        self.execution_gateway = execution_gateway
        self.policies: dict[str, CLSPolicy] = {}
        self.masking_rules: dict[str, CLSMaskingRule] = {}
        self.permissions: dict[str, CLSColumnPermission] = {}
        if self.policy_repository:
            self.policies = {
                policy.policy_id: policy for policy in self.policy_repository.find_all()}

    def _persist(self, policy: CLSPolicy) -> None:
        """Execute the persist operation."""
        if self.policy_repository:
            self.policy_repository.save(policy)

    # =========================================================================
    # POLICY MANAGEMENT
    # =========================================================================

    def create_policy(
        self,
        table_name: str,
        policy_name: str,
        database_name: str = "",
        schema_name: str = "",
        description: str = "",
        owner: str | None = None,
        owner_role_type: str | None = None,
        created_by: str = "",
    ) -> Result[CLSPolicy]:
        """Create new CLS policy.

        Args:
            table_name: Name of the table
            policy_name: Name of the policy
            database_name: Database the table belongs to, for real deployment
            schema_name: Schema the table belongs to, for real deployment
            description: Policy description
            owner: Account or database role that owns this policy's governance record
            owner_role_type: "ROLE" or "DATABASE_ROLE"
            created_by: User who created the policy

        Returns:
            Result containing the created policy
        """
        try:
            policy_id = f"cls_{uuid4().hex[:8]}"
            policy = CLSPolicy(
                policy_id=policy_id,
                policy_name=policy_name,
                table_name=table_name,
                database_name=database_name,
                schema_name=schema_name,
                description=description,
                owner=owner,
                owner_role_type=owner_role_type,
                created_by=created_by,
                created_at=datetime.now(UTC).isoformat(),
            )
            self.policies[policy_id] = policy
            if self.policy_repository:
                self.policy_repository.save(policy)

            self.audit_logger.log_success(
                action="create_policy",
                resource=policy_name,
                details={"table_name": table_name},
            )

            return Result.ok(policy)
        except AppError as e:
            self.audit_logger.log_failure(
                action="create_policy",
                resource=policy_name,
                reason=str(e),
            )
            return Result.fail([f"Error creating policy: {str(e)}"])

    def get_policy(self, policy_id: str) -> Result[CLSPolicy]:
        """Get policy by ID.

        Args:
            policy_id: ID of the policy

        Returns:
            Result containing the policy
        """
        policy = self.policies.get(policy_id)
        if policy:
            return Result.ok(policy)
        return Result.fail([f"Policy {policy_id} not found"])

    def delete_policy(self, policy_id: str) -> Result[None]:
        """Delete policy.

        Args:
            policy_id: ID of the policy to delete

        Returns:
            Result of deletion
        """
        try:
            if policy_id in self.policies:
                if self.policy_repository:
                    self.policy_repository.delete(policy_id)
                del self.policies[policy_id]
                self.audit_logger.log_success(
                    action="delete_policy",
                    resource=policy_id,
                )
                return Result.ok(None)
            return Result.fail([f"Policy {policy_id} not found"])
        except AppError as e:
            self.audit_logger.log_failure(
                action="delete_policy",
                resource=policy_id,
                reason=str(e),
            )
            return Result.fail([f"Error deleting policy: {str(e)}"])

    def transition_policy(self, policy_id: str, target_state: str) -> Result[CLSPolicy]:
        """Execute the transition policy operation."""
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])
        try:
            policy.transition(target_state)
        except ValueError as error:
            return Result.fail([str(error)])
        self.audit_logger.log_success(
            action="transition_policy", resource=policy_id, details={"state": target_state})
        if self.policy_repository:
            self.policy_repository.save(policy)
        return Result.ok(policy)

    # =========================================================================
    # COLUMN MANAGEMENT
    # =========================================================================

    def add_column_to_policy(
        self,
        policy_id: str,
        column: CLSColumnDefinition,
    ) -> Result[CLSPolicy]:
        """Add column to policy.

        Args:
            policy_id: ID of the policy
            column: Column definition

        Returns:
            Result containing updated policy
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        policy.columns.append(column)
        self._persist(policy)
        return Result.ok(policy)

    def classify_column(
        self,
        policy_id: str,
        column_name: str,
        sensitivity_level: str,
        contains_pii: bool = False,
    ) -> Result[CLSPolicy]:
        """Classify column with sensitivity level.

        Args:
            policy_id: ID of the policy
            column_name: Name of the column
            sensitivity_level: Sensitivity level
            contains_pii: Whether column contains PII

        Returns:
            Result containing updated policy
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        # Find and update column
        for col in policy.columns:
            if col.column_name == column_name:
                updated_col = CLSColumnDefinition(
                    table_name=col.table_name,
                    column_name=col.column_name,
                    data_type=col.data_type,
                    sensitivity_level=sensitivity_level,
                    contains_pii=contains_pii,
                )
                idx = policy.columns.index(col)
                policy.columns[idx] = updated_col
                self._persist(policy)
                return Result.ok(policy)

        return Result.fail([f"Column {column_name} not found"])

    # =========================================================================
    # MASKING RULE MANAGEMENT
    # =========================================================================

    @staticmethod
    def _masking_policy_name(table_name: str, column_name: str) -> str:
        """Deterministic masking-policy name for a column.

        Unlike RLS (many conditions can target the same column), a column can
        only ever hold one masking policy at a time, so no sequence number is
        needed to keep names unique.
        """
        slug = f"{table_name}_{column_name}_mask".lower()
        return "".join(char if char.isalnum() else "_" for char in slug).strip("_")

    def _deploy_masking_rule(self, policy: CLSPolicy, rule: CLSMaskingRule) -> str | None:
        """Create the real masking policy in the provider and attach it.

        Returns an error message on failure, or None on success/skip. Only
        attempted when there's a gateway and a database/schema to target -
        a policy created before this existed, with nothing set, is left as a
        governance record only, same as before.
        """
        if self.execution_gateway is None or not policy.database_name or not policy.schema_name:
            return None

        column_types = self.execution_gateway.get_column_types(
            policy.database_name, policy.schema_name, policy.table_name)
        data_type = column_types.get(rule.column_id.upper())
        if not data_type:
            return (
                f"Could not determine the data type for column '{rule.column_id}' on "
                f"{policy.table_name} - does it exist in that table? Columns found: "
                f"{', '.join(sorted(column_types)) or 'none'}"
            )

        unmask_roles = [
            permission.grantee_name for permission in policy.permissions
            if permission.column_id == rule.column_id
            and permission.grantee_type == "ROLE"
            and permission.permission_type == ColumnPermissionType.ALLOW.value
        ]

        try:
            expression = build_masking_expression(rule.strategy, data_type, unmask_roles)
        except UnsupportedMaskingStrategyError as e:
            return str(e)

        policy_name = self._masking_policy_name(policy.table_name, rule.column_id)
        create_sql = self.execution_gateway.sql_create_masking_policy(
            policy.database_name, policy.schema_name, policy_name,
            data_type, expression, rule.description or "",
        )
        created, create_error = self.execution_gateway.execute(create_sql)
        if not created:
            return f"Snowflake rejected the masking policy: {create_error}"

        already_attached = self.execution_gateway.get_masking_policy_references(
            policy.database_name, policy.schema_name, policy.table_name
        ).get(rule.column_id.upper()) == policy_name
        if already_attached:
            return None

        return self._attach_masking_policy(
            self.execution_gateway, policy, rule, policy_name)

    @staticmethod
    def _attach_masking_policy(
        gateway: CLSExecutionGateway, policy: CLSPolicy, rule: CLSMaskingRule, policy_name: str
    ) -> str | None:
        """Attach a created masking policy to its column, rolling back on failure."""
        attach_sql = gateway.sql_set_masking_policy_on_column(
            policy.database_name, policy.schema_name, policy.table_name,
            rule.column_id, policy_name,
        )
        attached, attach_error = gateway.execute(attach_sql)
        if attached:
            return None

        # Half-deployed (created but unattached) is worse than not deployed at
        # all - it looks configured but masks nothing - so roll the create back.
        drop_sql = gateway.sql_drop_masking_policy(
            policy.database_name, policy.schema_name, policy_name)
        gateway.execute(drop_sql)

        # Snowflake error 391820: the column is already a row-access-policy
        # argument, which a masking policy can never also attach to - this is
        # a structural conflict, not a transient failure, so say so plainly.
        if "391820" in attach_error:
            return (
                f"Column '{rule.column_id}' already has a row access policy attached to it "
                "and can't also have a masking policy - Snowflake keeps the two exclusive per "
                "column. Choose a different column to mask, or remove the row access policy "
                f"from '{rule.column_id}' first."
            )
        return (
            f"Snowflake rejected attaching the masking policy to {rule.column_id}: {attach_error}"
        )

    def create_masking_rule(
        self,
        policy_id: str,
        column_id: str,
        strategy: str,
        parameters: dict[str, Any] | None = None,
        created_by: str | None = None,
    ) -> Result[CLSMaskingRule]:
        """Create masking rule for column.

        Args:
            policy_id: ID of the policy
            column_id: ID of the column
            strategy: Masking strategy
            parameters: Strategy parameters
            created_by: Who created the rule, for audit attribution

        Returns:
            Result containing the created rule
        """
        if parameters is None:
            parameters = {}

        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])
        if policy.columns and not any(column.column_name == column_id for column in policy.columns):
            return Result.fail([f"Column {column_id} not found in policy {policy_id}"])
        if strategy not in {item.value for item in MaskingStrategy}:
            return Result.fail([f"Unsupported masking strategy: {strategy}"])

        rule_id = f"rule_{uuid4().hex[:8]}"
        rule = CLSMaskingRule(
            rule_id=rule_id,
            column_id=column_id,
            strategy=strategy,
            parameters=parameters,
            created_by=created_by,
            created_at=datetime.now(UTC).isoformat(),
        )

        # Deploy to the provider first: a governance record for a rule
        # Snowflake rejected would drift from reality immediately.
        deploy_error = self._deploy_masking_rule(policy, rule)
        if deploy_error:
            self.audit_logger.log_failure(
                action="create_masking_rule",
                resource=f"{policy.table_name}.{column_id}",
                reason=deploy_error,
            )
            return Result.fail([deploy_error])

        self.masking_rules[rule_id] = rule
        policy.masking_rules.append(rule)
        self._persist(policy)

        return Result.ok(rule)

    def suggest_masking_rules(self, policy_id: str) -> Result[list[CLSMaskingRule]]:
        """Suggest masking rules based on sensitivity levels.

        Args:
            policy_id: ID of the policy

        Returns:
            Result containing suggested rules
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        suggestions = []
        for col in policy.columns:
            if col.sensitivity_level == SensitivityLevel.RESTRICTED.value:
                rule = CLSMaskingRule(
                    rule_id=f"suggested_{uuid4().hex[:8]}",
                    column_id=col.column_name,
                    strategy=MaskingStrategy.HASH.value,
                    parameters={"algorithm": "SHA256"},
                )
                suggestions.append(rule)

        return Result.ok(suggestions)

    def update_masking_rule(
        self,
        policy_id: str,
        rule_id: str,
        strategy: str | None = None,
        parameters: dict[str, Any] | None = None,
    ) -> Result[CLSMaskingRule]:
        """Update masking rule.

        Args:
            policy_id: ID of the policy
            rule_id: ID of the rule
            strategy: New strategy (optional)
            parameters: New parameters (optional)

        Returns:
            Result containing updated rule
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        rule = self.masking_rules.get(rule_id)
        if not rule:
            return Result.fail([f"Rule {rule_id} not found"])
        if not any(existing.rule_id == rule_id for existing in policy.masking_rules):
            return Result.fail([f"Rule {rule_id} does not belong to policy {policy_id}"])
        updated_strategy = strategy or rule.strategy
        updated_parameters = parameters if parameters is not None else rule.parameters
        if updated_strategy not in {item.value for item in MaskingStrategy}:
            return Result.fail([f"Unsupported masking strategy: {updated_strategy}"])

        updated_rule = CLSMaskingRule(
            rule_id=rule.rule_id,
            column_id=rule.column_id,
            strategy=updated_strategy,
            parameters=updated_parameters,
            created_at=rule.created_at,
            updated_at=datetime.now(UTC).isoformat(),
        )

        self.masking_rules[rule_id] = updated_rule

        # Update in policy
        for i, r in enumerate(policy.masking_rules):
            if r.rule_id == rule_id:
                policy.masking_rules[i] = updated_rule
                break
        self._persist(policy)

        self.audit_logger.log_success(
            action="update_masking_rule",
            resource=rule_id,
        )

        return Result.ok(updated_rule)

    def delete_masking_rule(
        self,
        policy_id: str,
        rule_id: str,
    ) -> Result[None]:
        """Delete masking rule.

        Args:
            policy_id: ID of the policy
            rule_id: ID of the rule

        Returns:
            Result of deletion
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        if rule_id not in self.masking_rules:
            return Result.fail([f"Rule {rule_id} not found"])

        del self.masking_rules[rule_id]
        policy.masking_rules = [r for r in policy.masking_rules if r.rule_id != rule_id]
        self._persist(policy)

        self.audit_logger.log_success(
            action="delete_masking_rule",
            resource=rule_id,
        )

        return Result.ok(None)

    # =========================================================================
    # PERMISSION MANAGEMENT
    # =========================================================================

    def grant_column_permission(
        self,
        policy_id: str,
        column_id: str,
        grantee_type: str,
        grantee_name: str,
        permission_type: str,
        reason: str | None = None,
        masking_rule_id: str | None = None,
        granted_by: str | None = None,
    ) -> Result[CLSColumnPermission]:
        """Grant column permission.

        Args:
            policy_id: ID of the policy
            column_id: ID of the column
            grantee_type: Type of grantee (USER, ROLE, SERVICE)
            grantee_name: Name of the grantee
            permission_type: Type of permission
            reason: Reason for granting

        Returns:
            Result containing the permission
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        permission_id = f"perm_{uuid4().hex[:8]}"
        permission = CLSColumnPermission(
            permission_id=permission_id,
            column_id=column_id,
            grantee_type=grantee_type,
            grantee_name=grantee_name,
            permission_type=permission_type,
            reason=reason,
            masking_rule_id=masking_rule_id,
            granted_by=granted_by,
            created_at=datetime.now(UTC).isoformat(),
        )

        self.permissions[permission_id] = permission
        policy.permissions.append(permission)
        self._persist(policy)

        self.audit_logger.log_success(
            action="grant_column_permission",
            resource=f"{grantee_name}:{column_id}",
            details={"reason": reason},
        )

        return Result.ok(permission)

    def revoke_column_permission(
        self,
        policy_id: str,
        permission_id: str,
    ) -> Result[None]:
        """Revoke column permission.

        Args:
            policy_id: ID of the policy
            permission_id: ID of the permission

        Returns:
            Result of revocation
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        if permission_id not in self.permissions:
            return Result.fail([f"Permission {permission_id} not found"])

        del self.permissions[permission_id]
        policy.permissions = [p for p in policy.permissions if p.permission_id != permission_id]
        self._persist(policy)

        self.audit_logger.log_success(
            action="revoke_column_permission",
            resource=permission_id,
        )

        return Result.ok(None)

    def update_column_permission(
        self,
        policy_id: str,
        permission_id: str,
        permission_type: str | None = None,
        masking_rule_id: str | None = None,
        expires_at: Any = _UNSET,
    ) -> Result[CLSColumnPermission]:
        """Update column permission.

        Args:
            policy_id: ID of the policy
            permission_id: ID of the permission
            permission_type: New permission type (optional)
            masking_rule_id: ID of masking rule (optional)
            expires_at: New expiration. Pass None to clear it and grant
                indefinite access; omit it to leave the existing value alone.

        Returns:
            Result containing updated permission
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        permission = self.permissions.get(permission_id)
        if not permission:
            return Result.fail([f"Permission {permission_id} not found"])

        updated_permission = CLSColumnPermission(
            permission_id=permission.permission_id,
            column_id=permission.column_id,
            grantee_type=permission.grantee_type,
            grantee_name=permission.grantee_name,
            permission_type=permission_type or permission.permission_type,
            masking_rule_id=masking_rule_id or permission.masking_rule_id,
            # A sentinel distinguishes "not supplied" from an explicit None,
            # so callers can clear an expiry rather than only replace it.
            expires_at=permission.expires_at if expires_at is _UNSET else expires_at,
            created_at=permission.created_at,
        )

        self.permissions[permission_id] = updated_permission

        # Update in policy
        for i, p in enumerate(policy.permissions):
            if p.permission_id == permission_id:
                policy.permissions[i] = updated_permission
                break
            self._persist(policy)

        self.audit_logger.log_success(
            action="update_column_permission",
            resource=permission_id,
        )

        return Result.ok(updated_permission)

    # =========================================================================
    # ANALYSIS
    # =========================================================================

    def analyze_column_coverage(self, policy_id: str) -> Result[dict[str, Any]]:
        """Analyze column coverage in policy.

        Args:
            policy_id: ID of the policy

        Returns:
            Result containing analysis
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        total_columns = len(policy.columns)
        classified_columns = len([c for c in policy.columns if c.sensitivity_level])

        analysis = {
            "total_columns": total_columns,
            "classified_columns": classified_columns,
            "coverage_percent": (
                classified_columns / total_columns * 100) if total_columns > 0 else 0,
        }

        return Result.ok(analysis)

    def get_column_permissions_matrix(self, policy_id: str) -> Result[list[dict[str, Any]]]:
        """Get permission matrix for all columns.

        Args:
            policy_id: ID of the policy

        Returns:
            Result containing permission matrix
        """
        policy = self.policies.get(policy_id)
        if not policy:
            return Result.fail([f"Policy {policy_id} not found"])

        matrix = []
        for permission in policy.permissions:
            matrix.append({
                "column_id": permission.column_id,
                "grantee_name": permission.grantee_name,
                "permission_type": permission.permission_type,
            })

        return Result.ok(matrix)

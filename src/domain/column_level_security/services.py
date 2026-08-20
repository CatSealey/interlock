"""Column-Level Security (CLS) Service - Orchestrates CLS workflows."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from uuid import uuid4
from datetime import datetime

from src.domain.column_level_security.models import (
    CLSColumnDefinition,
    CLSMaskingRule,
    CLSPolicy,
    CLSColumnPermission,
    SensitivityLevel,
    ColumnPermissionType,
    MaskingStrategy,
)
from src.domain.core.contracts import Result, AuditLogger
from src.domain.column_level_security.contracts import CLSPolicyRepository

#: Distinguishes "argument omitted" from "explicitly set to None", so callers
#: can clear an optional value rather than only replace it.
_UNSET: Any = object()


class CLSService:
    """Service orchestrating Column-Level Security workflows."""

    def __init__(
            self,
            audit_logger: AuditLogger,
            validator: Any,
            policy_repository: Optional[CLSPolicyRepository] = None
        ) -> None:
        """Initialize CLS service.

        Args:
            audit_logger: Logger for audit trails
            validator: CLS validator
        """
        self.audit_logger = audit_logger
        self.validator = validator
        self.policy_repository = policy_repository
        self.policies: Dict[str, CLSPolicy] = {}
        self.masking_rules: Dict[str, CLSMaskingRule] = {}
        self.permissions: Dict[str, CLSColumnPermission] = {}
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
        description: str = "",
        created_by: str = "",
    ) -> Result[CLSPolicy]:
        """Create new CLS policy.

        Args:
            table_name: Name of the table
            policy_name: Name of the policy
            description: Policy description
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
                description=description,
                created_by=created_by,
                created_at=datetime.utcnow().isoformat(),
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
        except Exception as e:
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
        except Exception as e:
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

    def create_masking_rule(
        self,
        policy_id: str,
        column_id: str,
        strategy: str,
        parameters: Optional[Dict[str, Any]] = None,
        created_by: Optional[str] = None,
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
            created_at=datetime.utcnow().isoformat(),
        )

        self.masking_rules[rule_id] = rule
        policy.masking_rules.append(rule)
        self._persist(policy)

        return Result.ok(rule)

    def suggest_masking_rules(self, policy_id: str) -> Result[List[CLSMaskingRule]]:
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
        strategy: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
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
            updated_at=datetime.utcnow().isoformat(),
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
        reason: Optional[str] = None,
        masking_rule_id: Optional[str] = None,
        granted_by: Optional[str] = None,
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
            created_at=datetime.utcnow().isoformat(),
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
        permission_type: Optional[str] = None,
        masking_rule_id: Optional[str] = None,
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

    def analyze_column_coverage(self, policy_id: str) -> Result[Dict[str, Any]]:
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

    def get_column_permissions_matrix(self, policy_id: str) -> Result[List[Dict[str, Any]]]:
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

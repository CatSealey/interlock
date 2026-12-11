"""Drift Remediation Service - Fix detected RBAC drift with audit logging"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from datetime import datetime, timezone
from src.domain.core.contracts import AuditLogger
from src.domain.rbac.contracts import (
    RoleRepository,
    RBACExecutionGateway,
    RoleBindingRepository,
)
from src.domain.core.exceptions import AppError


class RemediationType(str, Enum):
    """Type of remediation action"""
    CREATE_ROLE = "CREATE_ROLE"
    DELETE_ROLE = "DELETE_ROLE"
    GRANT_ROLE = "GRANT_ROLE"
    REVOKE_ROLE = "REVOKE_ROLE"
    UPDATE_ROLE = "UPDATE_ROLE"


class RemediationStatus(str, Enum):
    """Status of a remediation action"""
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


@dataclass
class RemediationAction:
    """Represents a single remediation action to be applied"""
    action_id: str
    action_type: RemediationType
    target: str  # Role name
    details: Dict[str, Any] = field(default_factory=dict)
    status: RemediationStatus = RemediationStatus.PENDING
    error: Optional[str] = None
    dry_run: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "action_id": self.action_id,
            "action_type": self.action_type.value,
            "target": self.target,
            "details": self.details,
            "status": self.status.value,
            "error": self.error,
            "dry_run": self.dry_run,
        }


@dataclass
class RemediationResult:
    """Result of a remediation operation"""
    success: bool
    total_actions: int
    successful_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    actions: List[RemediationAction] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    dry_run: bool = True
    message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "success": self.success,
            "total_actions": self.total_actions,
            "successful_count": self.successful_count,
            "failed_count": self.failed_count,
            "skipped_count": self.skipped_count,
            "actions": [a.to_dict() for a in self.actions],
            "errors": self.errors,
            "timestamp": self.timestamp,
            "dry_run": self.dry_run,
            "message": self.message,
        }


class RemediationService:
    """Service for detecting and remediating RBAC drift"""

    # Snowflake built-in system roles - exclude from remediation
    SYSTEM_ROLES = {
        "ACCOUNTADMIN",
        "SECURITYADMIN",
        "USERADMIN",
        "SYSADMIN",
        "PUBLIC",
        "ORGADMIN",
        "SNOWFLAKE_LEARNING_ROLE",
    }

    def __init__(
        self,
        role_repository: RoleRepository,
        binding_repository: RoleBindingRepository,
        executor: Optional[RBACExecutionGateway] = None,
        audit_logger: Optional[AuditLogger] = None,
    ):
        """Initialize the component."""
        self.role_repo = role_repository
        self.binding_repo = binding_repository
        self.executor = executor
        self.audit = audit_logger

    def generate_remediation_plan(self) -> Dict[str, Any]:
        """
        Generate a remediation plan based on detected drift.

        Returns:
            Dict with plan details including missing and rogue roles
        """
        try:
            # Get roles from control layer
            control_roles = self.role_repo.find_all()
            control_role_names = set(r.role_name for r in control_roles) if control_roles else set()

            # Get actual roles from Snowflake
            actual_role_names: Set[str] = set()
            if self.executor:
                actual_provider_roles = self.executor.get_provider_roles()
                if actual_provider_roles:
                    actual_role_names = set(actual_provider_roles) - self.SYSTEM_ROLES

            # Identify missing (need creation) and rogue (need deletion) roles
            missing_roles = list(control_role_names - actual_role_names)
            rogue_roles = list(actual_role_names - control_role_names)

            actions: List[RemediationAction] = []

            # Generate CREATE actions for missing roles
            for role_name in missing_roles:
                role = next((r for r in control_roles if r.role_name == role_name), None)
                if role:
                    action_id = f"CREATE_{role_name}_{datetime.now(timezone.utc).timestamp()}"
                    actions.append(
                        RemediationAction(
                            action_id=action_id,
                            action_type=RemediationType.CREATE_ROLE,
                            target=role_name,
                            details={
                                "role_scope": role.role_scope,
                                "parent_role": role.parent_role_name,
                                "business_owner": role.business_owner,
                            },
                        )
                    )

            # Generate DELETE actions for rogue roles
            for role_name in rogue_roles:
                action_id = f"DELETE_{role_name}_{datetime.now(timezone.utc).timestamp()}"
                actions.append(
                    RemediationAction(
                        action_id=action_id,
                        action_type=RemediationType.DELETE_ROLE,
                        target=role_name,
                        details={"reason": "Role exists in Snowflake but not in control layer"},
                    )
                )

            return {
                "success": True,
                "plan_id": f"PLAN_{datetime.now(timezone.utc).timestamp()}",
                "total_actions": len(actions),
                "missing_roles_count": len(missing_roles),
                "rogue_roles_count": len(rogue_roles),
                "actions": [a.to_dict() for a in actions],
                "estimated_impact": {
                    "roles_to_create": len(missing_roles),
                    "roles_to_delete": len(rogue_roles),
                },
            }

        except AppError as e:
            if self.audit:
                self.audit.log_failure("GENERATE_REMEDIATION_PLAN", "reconciliation", [str(e)])
            return {
                "success": False,
                "error": str(e),
                "actions": [],
            }

    def remediate_drift(
        self,
        action_ids: Optional[List[str]] = None,
        action_types: Optional[List[str]] = None,
        dry_run: bool = True,
        reason: Optional[str] = None,
    ) -> RemediationResult:
        """
        Remediate detected drift with selective filtering.

        Args:
            action_ids: Specific action IDs to remediate (None = all)
            action_types: Filter by action types (None = all)
            dry_run: If True, simulate without applying changes
            reason: Reason for remediation

        Returns:
            RemediationResult with detailed results
        """
        try:
            # Generate plan
            plan = self.generate_remediation_plan()
            if not plan.get("success"):
                error_msg = plan.get("error", "Failed to generate plan")
                if self.audit:
                    self.audit.log_failure("REMEDIATE_DRIFT", "reconciliation", [error_msg])
                return RemediationResult(
                    success=False,
                    total_actions=0,
                    errors=[error_msg],
                    dry_run=dry_run,
                    message=error_msg,
                )

            all_actions: List[RemediationAction] = []
            for action_dict in plan.get("actions", []):
                action = RemediationAction(
                    action_id=action_dict["action_id"],
                    action_type=RemediationType(action_dict["action_type"]),
                    target=action_dict["target"],
                    details=action_dict["details"],
                    dry_run=dry_run,
                )
                all_actions.append(action)

            # Filter actions based on criteria
            filtered_actions = self._filter_actions(
                all_actions,
                action_ids=action_ids,
                action_types=action_types,
            )

            # Execute remediation
            result = self._execute_remediation(
                filtered_actions,
                dry_run=dry_run,
                reason=reason,
            )

            return result

        except AppError as e:
            if self.audit:
                self.audit.log_failure(
                    "REMEDIATE_DRIFT",
                    "reconciliation",
                    [str(e)],
                    reason=reason,
                )
            return RemediationResult(
                success=False,
                total_actions=0,
                errors=[str(e)],
                dry_run=dry_run,
                message=f"Remediation failed: {str(e)}",
            )

    def remediate_selective(
        self,
        items: List[Dict[str, Any]],
        dry_run: bool = True,
        reason: Optional[str] = None,
    ) -> RemediationResult:
        """
        Remediate specific drift items selectively.

        Args:
            items: List of drift items to remediate with actions
            dry_run: If True, simulate without applying changes
            reason: Reason for remediation

        Returns:
            RemediationResult with detailed results
        """
        try:
            actions: List[RemediationAction] = []

            # Convert items to remediation actions
            for idx, item in enumerate(items):
                action_type_str = item.get("action_type", item.get("type", "")).upper()
                if not action_type_str:
                    continue

                try:
                    action_type = RemediationType(action_type_str)
                    action = RemediationAction(
                        action_id=item.get(
                            "action_id", f"ACTION_{idx}_{datetime.now(timezone.utc).timestamp()}"
                        ),
                        action_type=action_type,
                        target=item.get("target", item.get("role_name", "")),
                        details=item.get("details", {}),
                        dry_run=dry_run,
                    )
                    actions.append(action)
                except ValueError:
                    # Invalid action type, skip
                    continue

            if not actions:
                return RemediationResult(
                    success=False,
                    total_actions=len(items),
                    errors=["No valid remediation actions found in request"],
                    dry_run=dry_run,
                    message="No valid remediation actions found",
                )

            # Execute remediation
            result = self._execute_remediation(
                actions,
                dry_run=dry_run,
                reason=reason,
            )

            return result

        except AppError as e:
            if self.audit:
                self.audit.log_failure(
                    "REMEDIATE_SELECTIVE",
                    "reconciliation",
                    [str(e)],
                    reason=reason,
                )
            return RemediationResult(
                success=False,
                total_actions=len(items),
                errors=[str(e)],
                dry_run=dry_run,
                message=f"Remediation failed: {str(e)}",
            )

    def remediate_bulk(
        self,
        action_type: str,
        targets: List[str],
        dry_run: bool = True,
        reason: Optional[str] = None,
    ) -> RemediationResult:
        """
        Remediate multiple items of the same type in bulk.

        Args:
            action_type: Type of remediation (CREATE_ROLE, DELETE_ROLE, etc.)
            targets: List of target role names
            dry_run: If True, simulate without applying changes
            reason: Reason for remediation

        Returns:
            RemediationResult with detailed results
        """
        try:
            action_type_enum = RemediationType(action_type.upper())

            actions: List[RemediationAction] = []
            for target in targets:
                action = RemediationAction(
                    action_id=f"{action_type}_{target}_{datetime.now(timezone.utc).timestamp()}",
                    action_type=action_type_enum,
                    target=target,
                    details={"reason": reason or "Bulk remediation"},
                    dry_run=dry_run,
                )
                actions.append(action)

            result = self._execute_remediation(
                actions,
                dry_run=dry_run,
                reason=reason,
            )

            return result

        except ValueError:
            error_msg = f"Invalid action type: {action_type}"
            if self.audit:
                self.audit.log_failure(
                    "REMEDIATE_BULK",
                    "reconciliation",
                    [error_msg],
                    reason=reason,
                )
            return RemediationResult(
                success=False,
                total_actions=len(targets),
                errors=[error_msg],
                dry_run=dry_run,
                message=error_msg,
            )
        except AppError as e:
            if self.audit:
                self.audit.log_failure(
                    "REMEDIATE_BULK",
                    "reconciliation",
                    [str(e)],
                    reason=reason,
                )
            return RemediationResult(
                success=False,
                total_actions=len(targets),
                errors=[str(e)],
                dry_run=dry_run,
                message=f"Bulk remediation failed: {str(e)}",
            )

    def _filter_actions(
        self,
        actions: List[RemediationAction],
        action_ids: Optional[List[str]] = None,
        action_types: Optional[List[str]] = None,
    ) -> List[RemediationAction]:
        """Filter remediation actions based on criteria"""
        filtered = actions

        if action_ids:
            action_id_set = set(action_ids)
            filtered = [a for a in filtered if a.action_id in action_id_set]

        if action_types:
            type_set = set(action_types)
            filtered = [a for a in filtered if a.action_type.value in type_set]

        return filtered

    def _execute_remediation(
        self,
        actions: List[RemediationAction],
        dry_run: bool = True,
        reason: Optional[str] = None,
    ) -> RemediationResult:
        """Execute remediation actions with audit logging"""
        result = RemediationResult(
            success=True,
            total_actions=len(actions),
            dry_run=dry_run,
            actions=actions.copy(),
        )

        if not actions:
            result.message = "No remediation actions to execute"
            return result

        for action in actions:
            try:
                if dry_run:
                    # Validate action without executing
                    if self._validate_action(action):
                        action.status = RemediationStatus.SUCCESS
                        result.successful_count += 1
                    else:
                        action.status = RemediationStatus.FAILED
                        action.error = "Action validation failed"
                        result.failed_count += 1
                else:
                    # Execute action
                    if self._execute_action(action, reason):
                        action.status = RemediationStatus.SUCCESS
                        result.successful_count += 1
                        if self.audit:
                            self.audit.log_success(
                                f"REMEDIATE_{action.action_type.value}",
                                target=action.target,
                                details=action.details,
                                reason=reason,
                            )
                    else:
                        action.status = RemediationStatus.FAILED
                        action.error = "Action execution failed"
                        result.failed_count += 1
                        if self.audit:
                            self.audit.log_failure(
                                f"REMEDIATE_{action.action_type.value}",
                                target=action.target,
                                errors=[action.error],
                                reason=reason,
                            )

            except AppError as e:
                action.status = RemediationStatus.FAILED
                action.error = str(e)
                result.failed_count += 1
                result.errors.append(f"{action.action_id}: {str(e)}")

                if self.audit:
                    self.audit.log_failure(
                        f"REMEDIATE_{action.action_type.value}",
                        target=action.target,
                        errors=[str(e)],
                        reason=reason,
                    )

        # Build result message
        if dry_run:
            result.message = (
                f"Dry run: {result.successful_count} actions would succeed, "
                f"{result.failed_count} would fail"
            )
        else:
            result.message = (
                f"Remediation complete: {result.successful_count} succeeded, "
                f"{result.failed_count} failed"
            )

        # Log overall operation
        if self.audit:
            if result.success and result.failed_count == 0:
                self.audit.log_success(
                    "REMEDIATE_DRIFT_BATCH",
                    target="reconciliation",
                    details={
                        "total": result.total_actions,
                        "successful": result.successful_count,
                        "dry_run": dry_run,
                    },
                    reason=reason,
                )
            else:
                self.audit.log_failure(
                    "REMEDIATE_DRIFT_BATCH",
                    target="reconciliation",
                    errors=result.errors,
                    reason=reason,
                )

        return result

    def _validate_action(self, action: RemediationAction) -> bool:
        """Validate that an action can be executed"""
        try:
            if action.action_type == RemediationType.CREATE_ROLE:
                # Check if role exists
                existing = self.role_repo.find_by_name(action.target)
                if existing:
                    return False  # Already exists
                return True

            elif action.action_type == RemediationType.DELETE_ROLE:
                # Check if role can be deleted (not system role)
                if action.target in self.SYSTEM_ROLES:
                    return False
                # Check if role exists
                if self.executor:
                    actual_roles = self.executor.get_provider_roles()
                    if actual_roles and action.target not in actual_roles:
                        return False  # Doesn't exist
                return True

            elif action.action_type in (RemediationType.GRANT_ROLE, RemediationType.REVOKE_ROLE):
                # Check if role exists
                if self.executor:
                    actual_roles = self.executor.get_provider_roles()
                    if actual_roles and action.target not in actual_roles:
                        return False
                return True

            return True

        except AppError as e:
            print(f"❌ Error validating action {action.action_id}: {str(e)}")
            return False

    def _execute_action(self, action: RemediationAction, reason: Optional[str] = None) -> bool:
        """Execute a remediation action"""
        try:
            if not self.executor:
                return False

            if action.action_type == RemediationType.CREATE_ROLE:
                comment = action.details.get("description") or reason or "Created by remediation"
                return self.executor.create_account_role(
                    role_name=action.target,
                    comment=comment,
                )

            elif action.action_type == RemediationType.DELETE_ROLE:
                return self.executor.delete_role(
                    role_name=action.target
                )

            elif action.action_type == RemediationType.GRANT_ROLE:
                grantee_type = action.details.get("grantee_type", "USER") or "USER"
                grantee_name = action.details.get("grantee_name") or ""

                if not grantee_name:
                    return False

                if grantee_type == "USER":
                    return self.executor.grant_role_to_user(
                        role_name=action.target,
                        user_name=grantee_name
                    )
                else:
                    return self.executor.grant_role_to_role(
                        parent_role=action.target,
                        child_role=grantee_name
                    )

            elif action.action_type == RemediationType.REVOKE_ROLE:
                grantee_type = action.details.get("grantee_type", "USER") or "USER"
                grantee_name = action.details.get("grantee_name") or ""

                if not grantee_name:
                    return False

                if grantee_type == "USER":
                    return self.executor.revoke_role_from_user(
                        role_name=action.target,
                        user_name=grantee_name
                    )
                else:
                    return self.executor.revoke_role_from_role(
                        parent_role=action.target,
                        child_role=grantee_name
                    )

            return False

        except AppError as e:
            print(f"❌ Error executing action {action.action_id}: {str(e)}")
            return False

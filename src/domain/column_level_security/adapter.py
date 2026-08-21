"""CLS Adapter - Bridges CLSService to API/UI layer (Adapter pattern)."""

from typing import Any, Dict, Optional
from src.domain.column_level_security.services import CLSService
from src.domain.column_level_security.models import (
    CLSColumnPermission,
    CLSMaskingRule,
    CLSPolicy,
)
from src.domain.core.exceptions import AppError


class CLSServiceAdapter:
    """Adapter providing API-friendly interface to CLS domain service."""

    def __init__(
        self,
        db_session: Optional[Any],
        workspace_id: int,
        connector_id: int,
        service: CLSService,
    ) -> None:
        """Initialize CLS adapter.

        Args:
            db_session: Database session (optional, for future persistence)
            workspace_id: Workspace identifier
            connector_id: Connector identifier
            service: Fully configured CLS domain service
        """
        self.db_session = db_session
        self.workspace_id = workspace_id
        self.connector_id = connector_id
        self.service = service

    # =========================================================================
    # POLICY ENDPOINTS
    # =========================================================================

    def create_column_security_policy(
        self,
        table_name: str,
        policy_name: str,
        description: Optional[str] = None,
        created_by: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a column security policy.

        Args:
            table_name: Name of the table
            policy_name: Name of the policy
            description: Policy description
            created_by: User creating the policy

        Returns:
            Dictionary with success status and policy data
        """
        try:
            policy_id = f"cls_{self.workspace_id}_{policy_name}".lower()
            policy = CLSPolicy(
                policy_id=policy_id,
                table_name=table_name,
                policy_name=policy_name,
                description=description or "",
                created_by=created_by or "",
            )
            self.service.policies[policy_id] = policy
            return {
                "success": True,
                "policy": {
                    "policy_id": policy.policy_id,
                    "policy_name": policy.policy_name,
                    "table_name": policy.table_name,
                    "description": policy.description,
                },
            }
        except AppError as e:
            return {"success": False, "error": str(e)}

    def list_column_security_policies(self) -> Dict[str, Any]:
        """List all column security policies.

        Returns:
            Dictionary with success status and policies list
        """
        try:
            policies = [
                {
                    "policy_id": p.policy_id,
                    "policy_name": p.policy_name,
                    "table_name": p.table_name,
                    "description": p.description,
                }
                for p in self.service.policies.values()
            ]
            return {"success": True, "policies": policies, "count": len(policies)}
        except AppError as e:
            return {"success": False, "error": str(e)}

    def get_policy(self, policy_id: str) -> Dict[str, Any]:
        """Get a specific policy by ID.

        Args:
            policy_id: Policy identifier

        Returns:
            Dictionary with success status and policy data
        """
        try:
            policy = self.service.policies.get(policy_id)
            if not policy:
                return {"success": False, "error": f"Policy {policy_id} not found"}
            return {
                "success": True,
                "policy": {
                    "policy_id": policy.policy_id,
                    "policy_name": policy.policy_name,
                    "table_name": policy.table_name,
                    "description": policy.description,
                },
            }
        except AppError as e:
            return {"success": False, "error": str(e)}

    def delete_policy(self, policy_id: str) -> Dict[str, Any]:
        """Delete a policy.

        Args:
            policy_id: Policy identifier

        Returns:
            Dictionary with success status
        """
        try:
            if policy_id in self.service.policies:
                del self.service.policies[policy_id]
                return {"success": True, "message": f"Policy {policy_id} deleted"}
            return {"success": False, "error": f"Policy {policy_id} not found"}
        except AppError as e:
            return {"success": False, "error": str(e)}

    # =========================================================================
    # MASKING RULE ENDPOINTS
    # =========================================================================

    def create_masking_rule(
        self,
        policy_id: str,
        column_id: str,
        strategy: str,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a masking rule.

        Args:
            policy_id: ID of the policy
            column_id: ID of the column
            strategy: Masking strategy
            parameters: Strategy parameters

        Returns:
            Dictionary with success status and rule data
        """
        try:
            rule_id = f"rule_{policy_id}_{column_id}".lower()
            rule = CLSMaskingRule(
                rule_id=rule_id,
                column_id=column_id,
                strategy=strategy,
                parameters=parameters or {},
            )
            self.service.masking_rules[rule_id] = rule
            return {
                "success": True,
                "rule": {
                    "rule_id": rule.rule_id,
                    "column_id": rule.column_id,
                    "strategy": rule.strategy,
                },
            }
        except AppError as e:
            return {"success": False, "error": str(e)}

    def list_masking_rules(self, policy_id: Optional[str] = None) -> Dict[str, Any]:
        """List masking rules, optionally only those belonging to one policy.

        Args:
            policy_id: Optional policy ID to filter rules

        Returns:
            Dictionary with success status and rules list
        """
        try:
            if policy_id is None:
                selected = list(self.service.masking_rules.values())
            else:
                policy = self.service.policies.get(policy_id)
                if policy is None:
                    return {"success": False, "error": f"Policy {policy_id} not found"}
                # A policy owns its masking rules; resolve through the service's
                # registry so the shape matches the unfiltered branch.
                owned = {rule.rule_id for rule in policy.masking_rules}
                selected = [
                    rule for rule_id, rule in self.service.masking_rules.items()
                    if rule_id in owned
                ]

            rules = [
                {
                    "rule_id": r.rule_id,
                    "column_id": r.column_id,
                    "strategy": r.strategy,
                }
                for r in selected
            ]
            return {"success": True, "rules": rules, "count": len(rules)}
        except AppError as e:
            return {"success": False, "error": str(e)}

    def update_masking_rule(
        self,
        rule_id: str,
        strategy: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Update a masking rule.

        Args:
            rule_id: Rule identifier
            strategy: New strategy (optional)
            parameters: New parameters (optional)

        Returns:
            Dictionary with success status
        """
        try:
            rule = self.service.masking_rules.get(rule_id)
            if not rule:
                return {"success": False, "error": f"Rule {rule_id} not found"}

            if strategy:
                rule.strategy = strategy
            if parameters:
                rule.parameters = parameters

            return {"success": True, "rule": {"rule_id": rule.rule_id}}
        except AppError as e:
            return {"success": False, "error": str(e)}

    def delete_masking_rule(self, rule_id: str) -> Dict[str, Any]:
        """Delete a masking rule.

        Args:
            rule_id: Rule identifier

        Returns:
            Dictionary with success status
        """
        try:
            if rule_id in self.service.masking_rules:
                del self.service.masking_rules[rule_id]
                return {"success": True, "message": f"Rule {rule_id} deleted"}
            return {"success": False, "error": f"Rule {rule_id} not found"}
        except AppError as e:
            return {"success": False, "error": str(e)}

    # =========================================================================
    # PERMISSION ENDPOINTS
    # =========================================================================

    def grant_column_permission(
        self,
        column_id: str,
        grantee_type: str,
        grantee_name: str,
        permission_type: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Grant column permission.

        Args:
            column_id: Column identifier
            grantee_type: Type of grantee (USER, ROLE)
            grantee_name: Name of grantee
            permission_type: Type of permission
            reason: Reason for granting

        Returns:
            Dictionary with success status
        """
        try:
            permission_id = f"perm_{column_id}_{grantee_name}".lower()

            permission = CLSColumnPermission(
                permission_id=permission_id,
                column_id=column_id,
                grantee_type=grantee_type,
                grantee_name=grantee_name,
                permission_type=permission_type,
            )
            self.service.permissions[permission_id] = permission
            # This adapter mutates state directly rather than delegating, so it
            # must record its own audit entry.
            self.service.audit_logger.log_success(
                action="grant_column_permission",
                resource=permission_id,
                details={"reason": reason} if reason else None,
            )
            return {
                "success": True,
                "permission": {
                    "permission_id": permission_id,
                    "column_id": column_id,
                    "grantee_name": grantee_name,
                },
            }
        except AppError as e:
            return {"success": False, "error": str(e)}

    def revoke_column_permission(self, permission_id: str) -> Dict[str, Any]:
        """Revoke column permission.

        Args:
            permission_id: Permission identifier

        Returns:
            Dictionary with success status
        """
        try:
            if permission_id in self.service.permissions:
                del self.service.permissions[permission_id]
                self.service.audit_logger.log_success(
                    action="revoke_column_permission",
                    resource=permission_id,
                )
                return {"success": True, "message": f"Permission {permission_id} revoked"}
            return {"success": False, "error": f"Permission {permission_id} not found"}
        except AppError as e:
            return {"success": False, "error": str(e)}

    def list_permissions(self, column_id: Optional[str] = None) -> Dict[str, Any]:
        """List column permissions.

        Args:
            column_id: Optional column ID to filter

        Returns:
            Dictionary with success status and permissions list
        """
        try:
            permissions = list(self.service.permissions.values())
            if column_id:
                permissions = [p for p in permissions if p.column_id == column_id]

            return {
                "success": True,
                "permissions": [
                    {
                        "permission_id": p.permission_id,
                        "column_id": p.column_id,
                        "grantee_name": p.grantee_name,
                    }
                    for p in permissions
                ],
            }
        except AppError as e:
            return {"success": False, "error": str(e)}

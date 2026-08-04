"""RLS Adapter - Bridges RLSService to API/UI layer (Adapter pattern).

Architecture:
- Converts domain Result types to API-friendly dictionaries
- Maintains strong typing for all operations
- Follows SOLID principles: Single Responsibility (API translation only)
"""

from typing import Any, Dict, List, Optional
from src.domain.rls.services import RLSService
from src.domain.rls.contracts import RLSPolicyDTO, RLSAssignmentDTO
from src.domain.core.contracts import Result


class RLSServiceAdapter:
    """Adapter translating RLS domain service to API responses.

    Responsibility: Convert strongly-typed domain results to API dictionaries.
    Does NOT add business logic - delegates to RLSService.
    """

    def __init__(
        self,
        db: Optional[Any],
        connector_id: int,
        workspace_id: int,
        service: Optional[RLSService] = None,
    ) -> None:
        """Initialize RLS adapter.

        Args:
            db: Database connection (reserved for future persistence layer)
            connector_id: Connector identifier for this workspace integration
            workspace_id: Workspace identifier
            service: The RLS service to delegate to. When omitted, an unwired
                service is created and its dependencies must be assigned before
                use — the previous constructor did this implicitly but passed
                too few arguments, so it raised TypeError for every caller.
        """
        self.db = db
        self.connector_id = connector_id
        self.workspace_id = workspace_id
        self.service: RLSService = service or RLSService(
            policy_repository=None,  # type: ignore[arg-type]
            assignment_repository=None,  # type: ignore[arg-type]
            validator=None,  # type: ignore[arg-type]
            audit_logger=None,  # type: ignore[arg-type]
        )

    # =========================================================================
    # POLICY ENDPOINTS
    # =========================================================================

    def create_policy(
        self,
        policy_name: str,
        table_name: str,
        policy_type: str,
        expression: str,
        schema_name: Optional[str] = None,
        database_name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create an RLS policy via domain service.

        Args:
            policy_name: Name of the policy
            table_name: Name of the table
            policy_type: Type of policy (MASKING, ROW_ACCESS)
            expression: Policy expression
            schema_name: Schema name (optional)
            database_name: Database name (optional)
            description: Policy description (optional)

        Returns:
            API response: {"success": bool, "policy": {...}} or {"success": false, "error": "..."}
        """
        policy_dto = RLSPolicyDTO(
            policy_name=policy_name,
            table_name=table_name,
            policy_type=policy_type,
            expression=expression,
            schema_name=schema_name,
            database_name=database_name,
            description=description,
        )

        result = self.service.create_policy(policy_dto)

        if result.is_success() and result.value is not None:
            policy = result.value
            return {
                "success": True,
                "policy": {
                    "policy_name": policy.policy_name,
                    "table_name": policy.table_name,
                    "policy_type": policy.policy_type,
                    "expression": policy.expression,
                },
            }

        return {"success": False, "error": result.errors or ["Failed to create policy"]}

    def list_policies(self) -> Dict[str, Any]:
        """List all RLS policies.

        Returns:
            API response: {"success": bool, "policies": [...], "count": int}
        """
        result = self.service.get_all_policies()

        if result.is_success():
            policies = result.value or []
            return {
                "success": True,
                "policies": [
                    {
                        "policy_name": p.policy_name,
                        "table_name": p.table_name,
                        "policy_type": p.policy_type,
                    }
                    for p in policies
                ],
                "count": len(policies),
            }

        return {"success": False, "error": result.errors or ["Failed to list policies"]}

    def get_policy(self, policy_name: str) -> Dict[str, Any]:
        """Get a specific policy by name.

        Args:
            policy_name: Name of the policy

        Returns:
            API response: {"success": bool, "policy": {...}} or error
        """
        result = self.service.get_policy(policy_name)

        if result.is_success() and result.value is not None:
            policy = result.value
            return {
                "success": True,
                "policy": {
                    "policy_name": policy.policy_name,
                    "table_name": policy.table_name,
                    "policy_type": policy.policy_type,
                },
            }

        return {"success": False, "error": [f"Policy {policy_name} not found"]}

    def delete_policy(self, policy_name: str) -> Dict[str, Any]:
        """Delete a policy.

        Args:
            policy_name: Name of the policy

        Returns:
            API response: {"success": bool}
        """
        result = self.service.delete_policy(policy_name)

        if result.is_success():
            return {"success": True}

        return {"success": False, "error": result.errors or ["Failed to delete policy"]}

    # =========================================================================
    # ASSIGNMENT ENDPOINTS
    # =========================================================================

    def assign_policy(
        self,
        policy_name: str,
        grantee_type: str,
        grantee_name: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Assign a policy to a grantee.

        Args:
            policy_name: Name of the policy
            grantee_type: Type of grantee (USER, ROLE)
            grantee_name: Name of grantee
            reason: Reason for assignment (optional)

        Returns:
            API response: {"success": bool, "assignment": {...}}
        """
        assignment_dto = RLSAssignmentDTO(
            assignment_id="",  # Service generates ID
            policy_name=policy_name,
            grantee_type=grantee_type,
            grantee_name=grantee_name,
            assignment_reason=reason,
        )

        result = self.service.assign_policy(assignment_dto)

        if result.is_success() and result.value is not None:
            assignment = result.value
            return {
                "success": True,
                "assignment": {
                    "assignment_id": assignment.assignment_id,
                    "policy_name": assignment.policy_name,
                    "grantee_name": assignment.grantee_name,
                },
            }

        return {"success": False, "error": result.errors or ["Failed to assign policy"]}

    def get_assignments_by_policy(self, policy_name: str) -> Dict[str, Any]:
        """Get all assignments for a policy.

        Args:
            policy_name: Name of the policy

        Returns:
            API response: {"success": bool, "assignments": [...]}
        """
        result = self.service.get_assignments_by_policy(policy_name)

        if result.is_success():
            assignments = result.value or []
            return {
                "success": True,
                "assignments": [
                    {
                        "assignment_id": a.assignment_id,
                        "grantee_name": a.grantee_name,
                        "grantee_type": a.grantee_type,
                    }
                    for a in assignments
                ],
                "count": len(assignments),
            }

        return {"success": False, "error": result.errors or ["Failed to get assignments"]}

    def revoke_assignment(self, assignment_id: str) -> Dict[str, Any]:
        """Revoke a policy assignment.

        Args:
            assignment_id: ID of the assignment

        Returns:
            API response: {"success": bool}
        """
        result = self.service.revoke_assignment(assignment_id)

        if result.is_success():
            return {"success": True}

        return {"success": False, "error": result.errors or ["Failed to revoke assignment"]}


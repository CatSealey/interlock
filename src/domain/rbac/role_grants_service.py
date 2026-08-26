"""Role Grants Service - Grant inspection and mutation operations

Handles querying current grants on roles and modifying them through
bulk operations with comprehensive validation.
"""

from typing import Any, Dict, List, Optional, Tuple, cast
from dataclasses import dataclass
from src.domain.core.contracts import Result, AuditLogger
from src.domain.rbac.contracts import (
    RoleRepository,
    RoleValidator,
    RBACExecutionGateway,
)


@dataclass(frozen=True)
class GrantInfo:
    """Information about a single grant"""

    privilege: str
    object_type: str
    object_name: Optional[str] = None
    with_grant_option: bool = False


@dataclass(frozen=True)
class RoleGrants:
    """Complete grant information for a role"""

    role_name: str
    grants: List[GrantInfo]
    parents: List[str]  # Roles that this role is granted TO
    children: List[str]  # Roles granted TO this role


class RoleGrantsService:
    """
    Service for role grant inspection and mutation.

    Single Responsibility: Handle grant-related operations (query and modify)
    """

    def __init__(
        self,
        role_repository: RoleRepository,
        validator: RoleValidator,
        audit_logger: AuditLogger,
        executor: Optional[RBACExecutionGateway] = None,
    ) -> None:
        """Initialize the component."""
        self.role_repo = role_repository
        self.validator = validator
        self.audit = audit_logger
        self.executor = executor

    # ============================================================================
    # GRANT INSPECTION
    # ============================================================================

    def get_role_grants(self, role_name: str) -> Result[RoleGrants]:
        """
        Inspect all grants on a specific role.

        Returns:
            RoleGrants with:
            - Direct object/privilege grants on this role
            - Parent roles (roles this role is granted TO)
            - Child roles (roles granted TO this role)
        """
        try:
            # Step 1: Validate role exists
            role = self.role_repo.find_by_name(role_name)
            provider_role = False
            if not role and self.executor:
                try:
                    provider_roles = self.executor.get_provider_roles()
                    provider_role = any(
                        str(provider_role_name).upper() == role_name.upper()
                        for provider_role_name in provider_roles
                    )
                except (OSError, RuntimeError, ValueError, TypeError):
                    provider_role = False

            if not role and not provider_role:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("GET_ROLE_GRANTS", role_name, [msg])
                return Result.fail([msg])

            # Step 2: Query grants from executor if available
            grants: List[GrantInfo] = []
            parents: List[str] = []
            children: List[str] = []

            if self.executor:
                try:
                    # Get privilege grants on this role
                    grants = self._query_object_grants(role_name)

                    # Get role hierarchy for this role
                    parents, children = self._query_role_hierarchy(role_name)
                except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
                    # If query fails, continue with empty lists
                    self.audit.log_failure(
                        "QUERY_ROLE_GRANTS",
                        role_name,
                        [f"Failed to query grants: {error}"],
                    )

            # Step 3: Audit and return
            self.audit.log_success(
                "GET_ROLE_GRANTS",
                role_name,
                {
                    "grant_count": len(grants),
                    "parent_count": len(parents),
                    "child_count": len(children),
                },
            )

            result = RoleGrants(
                role_name=role_name,
                grants=grants,
                parents=parents,
                children=children,
            )

            return Result.ok(result)

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            msg = f"Error retrieving role grants: {error}"
            self.audit.log_failure("GET_ROLE_GRANTS", role_name, [msg])
            return Result.fail([msg])

    def _query_object_grants(self, role_name: str) -> List[GrantInfo]:
        """Query object/privilege grants on a role from Snowflake"""
        if not self.executor:
            return []

        try:
            gateway = cast(Any, self.executor)
            rows = gateway.get_role_object_grants(role_name)

            grants = []
            for row_obj in rows:
                row = dict(row_obj)
                privilege = row.get("PRIVILEGE") or row.get("privilege", "")
                object_type = row.get("GRANTED_ON") or row.get("granted_on", "")
                object_name = row.get("NAME") or row.get("name")

                with_grant_option = (
                    row.get("WITH_GRANT_OPTION")
                    or row.get("with_grant_option")
                    or row.get("GRANT_OPTION")
                    or row.get("grant_option")
                    or row.get("IS_GRANT_OPTION")
                    or row.get("is_grant_option")
                    or False
                )

                if isinstance(with_grant_option, str):
                    with_grant_option = with_grant_option.strip().lower() in {
                        "true", "1", "yes", "y"
                    }

                grants.append(
                    GrantInfo(
                        privilege=privilege,
                        object_type=object_type,
                        object_name=object_name,
                        with_grant_option=with_grant_option,
                    )
                )

            return grants

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            print(f"❌ Failed to query grants for {role_name}: {error}")
            return []

    def _query_role_hierarchy(self, role_name: str) -> Tuple[List[str], List[str]]:
        """Query role hierarchy: which roles grant this role, and which roles this role grants to"""
        if not self.executor:
            return [], []

        try:
            # Get role hierarchy from executor
            hierarchy = self.executor.get_actual_role_hierarchy()

            parents = []
            children = []

            # Find parents: roles that have this role granted to them
            for parent, children_list in hierarchy.items():
                if role_name.upper() in [c.upper() for c in children_list]:
                    parents.append(parent)

            # Find children: roles granted to this role
            if role_name.upper() in hierarchy:
                children = hierarchy[role_name.upper()]

            return parents, children

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            print(f"❌ Failed to query role hierarchy for {role_name}: {error}")
            return [], []

    # ============================================================================
    # GRANT MUTATIONS - SINGLE OPERATIONS
    # ============================================================================

    def preview_privilege_changes(
        self,
        role_name: str,
        object_type: str,
        object_name: Optional[str],
        desired_privileges: List[str],
    ) -> Result[Dict[str, Any]]:
        """Compare a desired object privilege set with the current provider state."""
        validation_errors = [
            error
            for privilege in desired_privileges
            for error in self._validate_privilege_grant(privilege, object_type, object_name)
        ]
        if validation_errors:
            return Result.fail(validation_errors)

        grants_result = self.get_role_grants(role_name)
        if not grants_result.success or grants_result.value is None:
            return Result.fail(grants_result.errors or ["Failed to inspect role grants"])

        normalized_name = (object_name or "").upper()
        current_privileges = {
            grant.privilege.upper()
            for grant in grants_result.value.grants
            if grant.object_type.upper() == object_type.upper()
            and (grant.object_name or "").upper() == normalized_name
        }
        desired = {privilege.upper() for privilege in desired_privileges}

        return Result.ok(
            {
                "role_name": role_name,
                "object_type": object_type.upper(),
                "object_name": object_name,
                "grants_to_add": sorted(desired - current_privileges),
                "grants_to_revoke": sorted(current_privileges - desired),
            }
        )

    def grant_privilege_to_role(
        self,
        role_name: str,
        privilege: str,
        object_type: str,
        object_name: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> Result[bool]:
        """
        Grant a privilege on an object to a role.

        Args:
            role_name: Target role to grant privilege to
            privilege: Privilege name (e.g., SELECT, USAGE, MONITOR)
            object_type: Object type (TABLE, SCHEMA, DATABASE, etc.)
            object_name: Specific object name (optional for object types like DATABASE)
            reason: Audit reason for the grant

        Returns:
            Result indicating success/failure
        """
        try:
            # Step 1: Validate role exists
            role = self.role_repo.find_by_name(role_name)
            if not role:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("GRANT_PRIVILEGE", role_name, [msg])
                return Result.fail([msg])

            # Step 2: Validate inputs
            errors = self._validate_privilege_grant(privilege, object_type, object_name)
            if errors:
                self.audit.log_failure("GRANT_PRIVILEGE", role_name, errors)
                return Result.fail(errors)

            # Step 3: Execute grant
            if self.executor:
                try:
                    success = self._execute_privilege_grant(
                        role_name, privilege, object_type, object_name
                    )
                    if not success:
                        msg = "Failed to grant privilege in Snowflake"
                        self.audit.log_failure("GRANT_PRIVILEGE", role_name, [msg])
                        return Result.fail([msg])
                except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
                    msg = f"Failed to execute privilege grant: {error}"
                    self.audit.log_failure("GRANT_PRIVILEGE", role_name, [msg])
                    return Result.fail([msg])

            # Step 4: Audit
            self.audit.log_success(
                "GRANT_PRIVILEGE",
                role_name,
                {
                    "privilege": privilege,
                    "object_type": object_type,
                    "object_name": object_name,
                    "reason": reason,
                },
            )

            return Result.ok(True)

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            msg = f"Error granting privilege: {error}"
            self.audit.log_failure("GRANT_PRIVILEGE", role_name, [msg])
            return Result.fail([msg])

    def revoke_privilege_from_role(
        self,
        role_name: str,
        privilege: str,
        object_type: str,
        object_name: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> Result[bool]:
        """
        Revoke a privilege on an object from a role.

        Args:
            role_name: Target role to revoke privilege from
            privilege: Privilege name to revoke
            object_type: Object type
            object_name: Specific object name
            reason: Audit reason for revocation

        Returns:
            Result indicating success/failure
        """
        try:
            # Step 1: Validate role exists
            role = self.role_repo.find_by_name(role_name)
            if not role:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("REVOKE_PRIVILEGE", role_name, [msg])
                return Result.fail([msg])

            # Step 2: Validate inputs
            errors = self._validate_privilege_revoke(privilege, object_type, object_name)
            if errors:
                self.audit.log_failure("REVOKE_PRIVILEGE", role_name, errors)
                return Result.fail(errors)

            # Step 3: Execute revoke
            if self.executor:
                try:
                    success = self._execute_privilege_revoke(
                        role_name, privilege, object_type, object_name
                    )
                    if not success:
                        msg = "Failed to revoke privilege in Snowflake"
                        self.audit.log_failure("REVOKE_PRIVILEGE", role_name, [msg])
                        return Result.fail([msg])
                except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
                    msg = f"Failed to execute privilege revoke: {error}"
                    self.audit.log_failure("REVOKE_PRIVILEGE", role_name, [msg])
                    return Result.fail([msg])

            # Step 4: Audit
            self.audit.log_success(
                "REVOKE_PRIVILEGE",
                role_name,
                {
                    "privilege": privilege,
                    "object_type": object_type,
                    "object_name": object_name,
                    "reason": reason,
                },
            )

            return Result.ok(True)

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            msg = f"Error revoking privilege: {error}"
            self.audit.log_failure("REVOKE_PRIVILEGE", role_name, [msg])
            return Result.fail([msg])

    # ============================================================================
    # GRANT MUTATIONS - BULK OPERATIONS
    # ============================================================================

    def add_grants_bulk(
        self,
        role_name: str,
        grants: List[Dict[str, Any]],
        reason: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """
        Add multiple grants to a role in a single operation.

        Args:
            role_name: Target role
            grants: List of grant dicts with keys:
                - privilege: Required privilege name
                - object_type: Required object type
                - object_name: Optional object name
            reason: Audit reason for bulk operation

        Returns:
            Result with summary: {
                'successful': int,
                'failed': int,
                'errors': List[str],
                'details': List[Dict] with individual results
            }
        """
        try:
            # Step 1: Validate role exists
            role = self.role_repo.find_by_name(role_name)
            if not role:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("ADD_GRANTS_BULK", role_name, [msg])
                return Result.fail([msg])

            # Step 2: Validate all grants upfront
            validation_errors = self._validate_bulk_grants(grants)
            if validation_errors:
                self.audit.log_failure("ADD_GRANTS_BULK", role_name, validation_errors)
                return Result.fail(validation_errors)

            # Step 3: Execute each grant
            results = []
            successful_count = 0
            failed_count = 0
            error_list = []

            for idx, grant_spec in enumerate(grants):
                try:
                    privilege = grant_spec.get("privilege") or ""
                    object_type = grant_spec.get("object_type") or ""
                    object_name = grant_spec.get("object_name", "")

                    if not privilege or not object_type:
                        results.append({
                            "index": idx,
                            "privilege": privilege,
                            "status": "FAILED",
                            "error": "privilege and object_type are required"
                        })
                        continue

                    if self.executor:
                        success = self._execute_privilege_grant(
                            role_name, privilege, object_type, object_name
                        )
                    else:
                        success = True

                    if success:
                        successful_count += 1
                        results.append(
                            {
                                "index": idx,
                                "privilege": privilege,
                                "object_type": object_type,
                                "object_name": object_name,
                                "status": "SUCCESS",
                            }
                        )
                    else:
                        failed_count += 1
                        error_msg = f"Failed to grant {privilege} on {object_type}"
                        error_list.append(error_msg)
                        results.append(
                            {
                                "index": idx,
                                "privilege": privilege,
                                "object_type": object_type,
                                "object_name": object_name,
                                "status": "FAILED",
                                "error": error_msg,
                            }
                        )

                except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
                    failed_count += 1
                    error_msg = str(error)
                    error_list.append(error_msg)
                    results.append(
                        {
                            "index": idx,
                            "privilege": grant_spec.get("privilege"),
                            "object_type": grant_spec.get("object_type"),
                            "status": "FAILED",
                            "error": error_msg,
                        }
                    )

            # Step 4: Audit
            self.audit.log_success(
                "ADD_GRANTS_BULK",
                role_name,
                {
                    "total": len(grants),
                    "successful": successful_count,
                    "failed": failed_count,
                    "reason": reason,
                },
            )

            return Result.ok(
                {
                    "role_name": role_name,
                    "successful": successful_count,
                    "failed": failed_count,
                    "total": len(grants),
                    "errors": error_list if error_list else None,
                    "details": results,
                }
            )

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            msg = f"Error in bulk grant operation: {error}"
            self.audit.log_failure("ADD_GRANTS_BULK", role_name, [msg])
            return Result.fail([msg])

    def revoke_grants_bulk(
        self,
        role_name: str,
        grants: List[Dict[str, Any]],
        reason: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """
        Revoke multiple grants from a role in a single operation.

        Args:
            role_name: Target role
            grants: List of grant dicts with keys:
                - privilege: Required privilege name
                - object_type: Required object type
                - object_name: Optional object name
            reason: Audit reason for bulk operation

        Returns:
            Result with summary similar to add_grants_bulk
        """
        try:
            # Step 1: Validate role exists
            role = self.role_repo.find_by_name(role_name)
            if not role:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("REVOKE_GRANTS_BULK", role_name, [msg])
                return Result.fail([msg])

            # Step 2: Validate all grants upfront
            validation_errors = self._validate_bulk_grants(grants)
            if validation_errors:
                self.audit.log_failure("REVOKE_GRANTS_BULK", role_name, validation_errors)
                return Result.fail(validation_errors)

            # Step 3: Execute each revocation
            results = []
            successful_count = 0
            failed_count = 0
            error_list = []

            for idx, grant_spec in enumerate(grants):
                try:
                    privilege = grant_spec.get("privilege") or ""
                    object_type = grant_spec.get("object_type") or ""
                    object_name = grant_spec.get("object_name", "")

                    if not privilege or not object_type:
                        results.append({
                            "index": idx,
                            "privilege": privilege,
                            "status": "FAILED",
                            "error": "privilege and object_type are required"
                        })
                        continue

                    if self.executor:
                        success = self._execute_privilege_revoke(
                            role_name, privilege, object_type, object_name
                        )
                    else:
                        success = True

                    if success:
                        successful_count += 1
                        results.append(
                            {
                                "index": idx,
                                "privilege": privilege,
                                "object_type": object_type,
                                "object_name": object_name,
                                "status": "SUCCESS",
                            }
                        )
                    else:
                        failed_count += 1
                        error_msg = f"Failed to revoke {privilege} on {object_type}"
                        error_list.append(error_msg)
                        results.append(
                            {
                                "index": idx,
                                "privilege": privilege,
                                "object_type": object_type,
                                "object_name": object_name,
                                "status": "FAILED",
                                "error": error_msg,
                            }
                        )

                except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
                    failed_count += 1
                    error_msg = str(error)
                    error_list.append(error_msg)
                    results.append(
                        {
                            "index": idx,
                            "privilege": grant_spec.get("privilege"),
                            "object_type": grant_spec.get("object_type"),
                            "status": "FAILED",
                            "error": error_msg,
                        }
                    )

            # Step 4: Audit
            self.audit.log_success(
                "REVOKE_GRANTS_BULK",
                role_name,
                {
                    "total": len(grants),
                    "successful": successful_count,
                    "failed": failed_count,
                    "reason": reason,
                },
            )

            return Result.ok(
                {
                    "role_name": role_name,
                    "successful": successful_count,
                    "failed": failed_count,
                    "total": len(grants),
                    "errors": error_list if error_list else None,
                    "details": results,
                }
            )

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            msg = f"Error in bulk revoke operation: {error}"
            self.audit.log_failure("REVOKE_GRANTS_BULK", role_name, [msg])
            return Result.fail([msg])

    # ============================================================================
    # VALIDATION HELPERS
    # ============================================================================

    def _validate_privilege_grant(
        self, privilege: str, object_type: str, object_name: Optional[str]
    ) -> List[str]:
        """Validate a single privilege grant"""
        del object_name  # Some providers allow unnamed database-level grants.
        errors = []

        if not privilege or not isinstance(privilege, str):
            errors.append("Privilege must be a non-empty string")

        if not object_type or not isinstance(object_type, str):
            errors.append("Object type must be a non-empty string")

        # Basic validation of object type
        valid_types = {
            "DATABASE",
            "SCHEMA",
            "TABLE",
            "VIEW",
            "WAREHOUSE",
            "FUNCTION",
            "PROCEDURE",
            "STAGE",
            "FILE FORMAT",
            "PIPE",
            "STREAM",
            "TASK",
            "INTEGRATION",
            "SECRET",
            "NETWORK POLICY",
            "ROLE",
        }
        if object_type.upper() not in valid_types:
            errors.append(f"Unknown object type: {object_type}")

        return errors

    def _validate_privilege_revoke(
        self, privilege: str, object_type: str, object_name: Optional[str]
    ) -> List[str]:
        """Validate a single privilege revoke"""
        # Same validation as grant
        return self._validate_privilege_grant(privilege, object_type, object_name)

    def _validate_bulk_grants(self, grants: List[Dict[str, Any]]) -> List[str]:
        """Validate a bulk grant/revoke operation"""
        errors = []

        if not grants or not isinstance(grants, list):
            errors.append("Grants must be a non-empty list")
            return errors

        if len(grants) > 1000:
            errors.append("Cannot process more than 1000 grants in a single operation")

        for idx, grant in enumerate(grants):
            if not isinstance(grant, dict):
                errors.append(f"Grant at index {idx} must be a dictionary")
                continue

            privilege: str = grant.get("privilege") or ""
            object_type: str = grant.get("object_type") or ""

            if not privilege:
                errors.append(f"Grant at index {idx} missing 'privilege'")
            if not object_type:
                errors.append(f"Grant at index {idx} missing 'object_type'")

            # Validate this specific grant only if both required fields present
            if privilege and object_type:
                grant_errors = self._validate_privilege_grant(
                    privilege, object_type, grant.get("object_name")
                )
                if grant_errors:
                    errors.extend([f"Grant {idx}: {err}" for err in grant_errors])

        return errors

    # ============================================================================
    # SNOWFLAKE EXECUTION HELPERS
    # ============================================================================

    def _execute_privilege_grant(
        self,
        role_name: str,
        privilege: str,
        object_type: str,
        object_name: Optional[str],
    ) -> bool:
        """Execute privilege grant in Snowflake"""
        if not self.executor or not self.executor.session:
            return False

        try:
            session = cast(Any, self.executor.session)
            gateway = cast(Any, self.executor)
            grant_sql = gateway.sql_grant_privilege_to_role(
                privilege, object_type, object_name, role_name
            )

            _, error = session.execute(grant_sql)
            if error:
                print(f"❌ Failed to grant {privilege}: {error}")
                return False

            return True

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            print(f"❌ Failed to execute grant: {error}")
            return False

    def _execute_privilege_revoke(
        self,
        role_name: str,
        privilege: str,
        object_type: str,
        object_name: Optional[str],
    ) -> bool:
        """Execute privilege revoke in Snowflake"""
        if not self.executor or not self.executor.session:
            return False

        try:
            session = cast(Any, self.executor.session)
            gateway = cast(Any, self.executor)
            revoke_sql = gateway.sql_revoke_privilege_from_role(
                privilege, object_type, object_name, role_name
            )

            _, error = session.execute(revoke_sql)
            if error:
                print(f"❌ Failed to revoke {privilege}: {error}")
                return False

            return True

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            print(f"❌ Failed to execute revoke: {error}")
            return False

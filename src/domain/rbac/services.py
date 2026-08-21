"""RBAC Service - Business logic orchestration"""

# Provider and repository boundaries intentionally normalize heterogeneous
# failures into Result values for the API layer.


from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.rbac.contracts import (
    RoleRepository,
    RoleBindingRepository,
    RoleValidator,
    RoleDefinitionDTO,
    RoleBindingDTO,
    RBACExecutionGateway,
)
from src.domain.core.exceptions import AppError


class RBACService:
    """
    Service for RBAC operations.

    Single Responsibility: Orchestrate RBAC business logic
    """

    def __init__(
        self,
        role_repository: RoleRepository,
        binding_repository: RoleBindingRepository,
        validator: RoleValidator,
        audit_logger: AuditLogger,
        executor: Optional[RBACExecutionGateway] = None,
    ) -> None:
        """Initialize the component."""
        self.role_repo = role_repository
        self.binding_repo = binding_repository
        self.validator = validator
        self.audit = audit_logger
        self.executor = executor

    # ============================================================================
    # ROLE MANAGEMENT
    # ============================================================================

    def generate_role_name(self, prefix: str, suffix: str) -> str:
        """
        Produce a standard role name based on the naming policy.
        Example: Produce 'ANALYTICS__READ' from ('ANALYTICS', 'READ')
        """
        prefix_clean = prefix.upper().strip()
        suffix_clean = suffix.strip()
        if suffix_clean.startswith("_"):
            suffix_clean = suffix_clean[1:]

        return f"{prefix_clean}__{suffix_clean}"

    def create_role(self, role_def: RoleDefinitionDTO) -> Result[RoleDefinitionDTO]:
        """
        Create new role with validation.

        Flow:
        1. Validate business rules
        2. Persist role
        3. Audit log action
        """
        # Step 1: Validate
        errors = self.validator.validate_definition(role_def)
        if errors:
            self.audit.log_failure("CREATE_ROLE", role_def.role_name, errors)
            return Result.fail(errors)

        # Step 2: Persist
        try:
            saved = self.role_repo.save(role_def)
        except AppError as e:
            error_msg = f"Failed to save role: {str(e)}"
            self.audit.log_failure("CREATE_ROLE", role_def.role_name, [error_msg])
            return Result.fail([error_msg])

        # Step 2b: Execute in Snowflake (if executor available)
        if self.executor:
            try:
                success = self.executor.create_account_role(
                    role_name=role_def.role_name,
                    comment=f"InterLock managed role - {role_def.role_scope}"
                )
                if not success:
                    error_msg = "Failed to create role in Snowflake"
                    self.audit.log_failure("CREATE_ROLE_SNOWFLAKE", role_def.role_name, [error_msg])
                    return Result.fail([error_msg])
            except AppError as e:
                error_msg = f"Failed to execute role creation in Snowflake: {str(e)}"
                self.audit.log_failure("CREATE_ROLE_SNOWFLAKE", role_def.role_name, [error_msg])
                return Result.fail([error_msg])

        # Step 3: Audit
        self.audit.log_success("CREATE_ROLE", role_def.role_name, {
            "scope": role_def.role_scope,
            "bespoke": role_def.is_bespoke,
        })

        return Result.ok(saved)

    def update_role(self, role_name: str, updates: Dict[str, Any]) -> Result[RoleDefinitionDTO]:
        """Update existing role"""
        # Step 1: Retrieve current
        current = self.role_repo.find_by_name(role_name)
        if not current:
            return Result.fail([f"Role '{role_name}' not found"])

        # Step 2: Apply updates and validate
        updated = RoleDefinitionDTO(
            role_name=current.role_name,
            role_scope=updates.get('role_scope', current.role_scope),
            access_level=updates.get('access_level', current.access_level),
            database_name=updates.get('database_name', current.database_name),
            schema_name=updates.get('schema_name', current.schema_name),
            parent_role_name=updates.get('parent_role_name', current.parent_role_name),
            is_bespoke=updates.get('is_bespoke', current.is_bespoke),
            is_enabled=updates.get('is_enabled', current.is_enabled),
            business_owner=updates.get('business_owner', current.business_owner),
        )

        errors = self.validator.validate_definition(updated)
        if errors:
            self.audit.log_failure("UPDATE_ROLE", role_name, errors)
            return Result.fail(errors)

        # Step 3: Persist
        try:
            saved = self.role_repo.save(updated)
        except AppError as e:
            return Result.fail([f"Failed to update role: {str(e)}"])

        # Step 4: Audit
        self.audit.log_success("UPDATE_ROLE", role_name, {"updates": updates})

        return Result.ok(saved)

    def archive_role(self, role_name: str) -> Result[RoleDefinitionDTO]:
        """Disable a managed role without dropping it from the provider."""
        current = self.role_repo.find_by_name(role_name)
        if not current:
            return Result.fail([f"Role '{role_name}' not found"])
        if not current.is_enabled:
            return Result.ok(current)

        archived = self.update_role(role_name, {"is_enabled": False})
        if archived.is_success():
            self.audit.log_success("ARCHIVE_ROLE", role_name, {"provider_role_dropped": False})
        return archived

    def get_all_roles(self) -> Result[List[RoleDefinitionDTO]]:
        """Retrieve all roles"""
        try:
            roles = self.role_repo.find_all()
            return Result.ok(roles)
        except AppError as e:
            return Result.fail([f"Error retrieving roles: {str(e)}"])

    def get_role(self, role_name: str) -> Result[Optional[RoleDefinitionDTO]]:
        """Retrieve specific role"""
        try:
            role = self.role_repo.find_by_name(role_name)
            return Result.ok(role)
        except AppError as e:
            return Result.fail([f"Error retrieving role: {str(e)}"])

    def get_all_role_names(self) -> Result[List[str]]:
        """Retrieve all role names"""
        try:
            names = self.role_repo.find_all_names()
            return Result.ok(names)
        except AppError as e:
            return Result.fail([f"Error retrieving role names: {str(e)}"])

    # ============================================================================
    # ROLE BINDING MANAGEMENT
    # ============================================================================

    def grant_role(self, binding_def: RoleBindingDTO) -> Result[RoleBindingDTO]:
        """
        Grant role to user/role with validation.

        Flow:
        1. Validate role exists
        2. Validate binding rules
        3. Persist binding
        4. Audit log
        """
        # Step 1: Validate role exists
        role = self.role_repo.find_by_name(binding_def.role_name)
        if not role:
            msg = f"Role '{binding_def.role_name}' does not exist"
            self.audit.log_failure("GRANT_ROLE", binding_def.role_name, [msg])
            return Result.fail([msg])

        # Step 2: Validate binding
        errors = self.validator.validate_binding(binding_def)
        if errors:
            self.audit.log_failure("GRANT_ROLE", binding_def.role_name, errors)
            return Result.fail(errors)

        # Step 2b: Validate hierarchy if granting role to role
        if binding_def.grantee_type == "ROLE":
            hierarchy_errors = self.validator.validate_hierarchy(
                parent_role=binding_def.grantee_name,
                child_role=binding_def.role_name,
            )
            if hierarchy_errors:
                self.audit.log_failure(
                    "GRANT_ROLE_HIERARCHY",
                    binding_def.role_name,
                    hierarchy_errors,
                )
                return Result.fail(hierarchy_errors)

        # Step 3: Persist
        try:
            saved = self.binding_repo.save(binding_def)
        except AppError as e:
            msg = f"Failed to grant role: {str(e)}"
            self.audit.log_failure("GRANT_ROLE", binding_def.role_name, [msg])
            return Result.fail([msg])

        # Step 3b: Execute in Snowflake (if executor available)
        if self.executor:
            try:
                if binding_def.grantee_type == "USER":
                    success = self.executor.grant_role_to_user(
                        role_name=binding_def.role_name,
                        user_name=binding_def.grantee_name,
                    )
                elif binding_def.grantee_type == "ROLE":
                    success = self.executor.grant_role_to_role(
                        parent_role=binding_def.grantee_name,
                        child_role=binding_def.role_name,
                    )
                else:
                    success = False

                if not success:
                    msg = "Failed to grant role in Snowflake"
                    self.audit.log_failure("GRANT_ROLE_SNOWFLAKE", binding_def.role_name, [msg])
                    return Result.fail([msg])
            except AppError as e:
                msg = f"Failed to execute role grant in Snowflake: {str(e)}"
                self.audit.log_failure("GRANT_ROLE_SNOWFLAKE", binding_def.role_name, [msg])
                return Result.fail([msg])

        # Step 4: Audit
        target = f"{binding_def.role_name} → {binding_def.grantee_name}"
        self.audit.log_success("GRANT_ROLE", target, {
            "grantee_type": binding_def.grantee_type,
            "reason": binding_def.binding_reason,
        })

        return Result.ok(saved)

    def revoke_role(self, role_name: str, grantee_name: str) -> Result[bool]:
        """Revoke role from user/role"""
        try:
            deleted = self.binding_repo.delete_binding(role_name, grantee_name)

            if deleted:
                # Execute in Snowflake (if executor available)
                if self.executor:
                    try:
                        success = self.executor.revoke_role_from_user(
                            role_name=role_name,
                            user_name=grantee_name,
                        )
                        if not success:
                            msg = "Failed to revoke role in Snowflake"
                            self.audit.log_failure("REVOKE_ROLE_SNOWFLAKE", role_name, [msg])
                            return Result.fail([msg])
                    except AppError as e:
                        msg = f"Failed to execute role revocation in Snowflake: {str(e)}"
                        self.audit.log_failure("REVOKE_ROLE_SNOWFLAKE", role_name, [msg])
                        return Result.fail([msg])

                target = f"{role_name} ← {grantee_name}"
                self.audit.log_success("REVOKE_ROLE", target, {})
                return Result.ok(True)
            else:
                msg = f"Role binding not found: {role_name} → {grantee_name}"
                return Result.fail([msg])

        except AppError as e:
            msg = f"Failed to revoke role: {str(e)}"
            self.audit.log_failure("REVOKE_ROLE", role_name, [msg])
            return Result.fail([msg])

    def get_role_bindings(self, role_name: str) -> Result[List[RoleBindingDTO]]:
        """Get all bindings for a role"""
        try:
            bindings = self.binding_repo.find_by_role(role_name)
            return Result.ok(bindings)
        except AppError as e:
            return Result.fail([f"Error retrieving role bindings: {str(e)}"])

    def get_grantee_roles(self, grantee_name: str) -> Result[List[RoleBindingDTO]]:
        """Get all roles assigned to a grantee"""
        try:
            bindings = self.binding_repo.find_by_grantee(grantee_name)
            return Result.ok(bindings)
        except AppError as e:
            return Result.fail([f"Error retrieving grantee roles: {str(e)}"])

    def get_all_role_bindings(self) -> Result[List[RoleBindingDTO]]:
        """Get all role bindings"""
        try:
            bindings = self.binding_repo.find_all()
            return Result.ok(bindings)
        except AppError as e:
            return Result.fail([f"Error retrieving role bindings: {str(e)}"])

    # ============================================================================
    # UTILITY
    # ============================================================================

    def is_protected_role(self, role_name: str) -> bool:
        """Check if role is system-protected"""
        return self.validator.is_protected_role(role_name)

    def update_role_parent(
        self,
        role_name: str,
        new_parent_name: Optional[str],
    ) -> Result[RoleDefinitionDTO]:
        """Update a role's parent (for hierarchy changes)"""
        try:
            # Retrieve current role
            current = self.role_repo.find_by_name(role_name)
            if not current:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("UPDATE_ROLE_PARENT", role_name, [msg])
                return Result.fail([msg])

            # Check for circular dependency if new parent is specified
            if new_parent_name:
                hierarchy_errors = self.validator.validate_hierarchy(
                    parent_role=new_parent_name,
                    child_role=role_name,
                )
                if hierarchy_errors:
                    self.audit.log_failure(
                        "UPDATE_ROLE_PARENT_HIERARCHY",
                        role_name,
                        hierarchy_errors,
                    )
                    return Result.fail(hierarchy_errors)

            # Update the role
            updated = RoleDefinitionDTO(
                role_name=current.role_name,
                role_scope=current.role_scope,
                access_level=current.access_level,
                database_name=current.database_name,
                schema_name=current.schema_name,
                parent_role_name=new_parent_name,
                is_bespoke=current.is_bespoke,
                is_enabled=current.is_enabled,
                business_owner=current.business_owner,
            )

            saved = self.role_repo.save(updated)
            self.audit.log_success("UPDATE_ROLE_PARENT", role_name, {
                "old_parent": current.parent_role_name,
                "new_parent": new_parent_name,
            })
            return Result.ok(saved)

        except AppError as e:
            msg = f"Failed to update role parent: {str(e)}"
            self.audit.log_failure("UPDATE_ROLE_PARENT", role_name, [msg])
            return Result.fail([msg])

    def update_role_owner(self, role_name: str, new_owner: str) -> Result[RoleDefinitionDTO]:
        """Update a role's business owner"""
        try:
            # Retrieve current role
            current = self.role_repo.find_by_name(role_name)
            if not current:
                msg = f"Role '{role_name}' not found"
                self.audit.log_failure("UPDATE_ROLE_OWNER", role_name, [msg])
                return Result.fail([msg])

            # Update the role
            updated = RoleDefinitionDTO(
                role_name=current.role_name,
                role_scope=current.role_scope,
                access_level=current.access_level,
                database_name=current.database_name,
                schema_name=current.schema_name,
                parent_role_name=current.parent_role_name,
                is_bespoke=current.is_bespoke,
                is_enabled=current.is_enabled,
                business_owner=new_owner,
            )

            saved = self.role_repo.save(updated)
            self.audit.log_success("UPDATE_ROLE_OWNER", role_name, {
                "old_owner": current.business_owner,
                "new_owner": new_owner,
            })
            return Result.ok(saved)

        except AppError as e:
            msg = f"Failed to update role owner: {str(e)}"
            self.audit.log_failure("UPDATE_ROLE_OWNER", role_name, [msg])
            return Result.fail([msg])

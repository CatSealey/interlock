"""Template Service - Deploy pre-built RBAC structures"""

import logging
from typing import Any

from src.domain.core.contracts import AuditLogger, Result
from src.domain.core.exceptions import AppError, InfrastructureError
from src.domain.rbac.contracts import (
    RBACExecutionGateway,
    RoleDefinitionDTO,
    RoleRepository,
)
from src.domain.rbac.template_definitions import get_all_templates, get_template_by_type
from src.domain.rbac.templates import RBACTemplate, TemplateGrant, TemplateRole, TemplateType

logger = logging.getLogger(__name__)
SYSTEM_ROLE_NAMES = {"ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC", "ORGADMIN"}
MIGRATION_ROUTING_THRESHOLD = 50


class TemplateDeploymentError(InfrastructureError):
    """Error during template deployment.

    Part of the AppError hierarchy so the ``except AppError`` handlers in this
    module catch it (reporting a failed ``Result``), and so it renders in the
    standard error envelope if it ever reaches the API boundary.
    """

    status_code = 502
    error_code = "TEMPLATE_DEPLOYMENT_FAILED"
    message = "The template could not be deployed."


class TemplateService:
    """Service for deploying pre-built RBAC templates"""

    def __init__(
        self,
        role_repository: RoleRepository,
        executor: RBACExecutionGateway | None = None,
        audit_logger: AuditLogger | None = None,
    ):
        """Initialize the component."""
        self.role_repo = role_repository
        self.executor = executor
        self.audit = audit_logger

    def get_available_templates(self) -> dict[str, RBACTemplate]:
        """Get all available templates"""
        return get_all_templates()

    def get_template_info(self, template_type: TemplateType) -> RBACTemplate | None:
        """Get template details without deploying"""
        try:
            return get_template_by_type(template_type)
        except KeyError:
            return None

    def validate_template(self, template: RBACTemplate) -> list[str]:
        """Validate template before deployment"""
        errors = template.validate()
        # Note: We don't check for existing roles here - if they exist,
        # we'll skip creation but still apply grants to populate parent relationships
        return errors

    def deploy_template(self, template: RBACTemplate) -> Result[dict[str, Any]]:
        """
        Deploy a template: create all roles and grants atomically.

        Returns Result with deployment details (roles created, grants applied, actions taken).
        """
        try:
            # Step 1: Validate
            validation_errors = self.validate_template(template)
            if validation_errors:
                if self.audit:
                    self.audit.log_failure("DEPLOY_TEMPLATE", template.name, validation_errors)
                return Result.fail(validation_errors)

            # Step 2: Create all roles in Snowflake (skip if already exist)
            created_roles: list[str] = []
            actions_taken: list[str] = []

            # Normalize existing roles to uppercase for comparison
            actual_provider_roles = self.executor.get_provider_roles() if self.executor else []
            existing_provider_roles = {r.upper() for r in actual_provider_roles}

            role_failure = self._deploy_roles(
                template, existing_provider_roles, created_roles, actions_taken
            )
            if role_failure:
                return role_failure

            # Step 3: Apply all grants and update role hierarchies
            applied_grants_details: list[str] = []
            grant_failure = self._apply_grants(
                template, existing_provider_roles, applied_grants_details, actions_taken
            )
            if grant_failure:
                return grant_failure

            # Step 5: Audit success
            if self.audit:
                self.audit.log_success("DEPLOY_TEMPLATE", template.name, {
                    "template_type": template.template_type.value,
                    "roles_created": len(created_roles),
                    "grants_applied": len(applied_grants_details),
                    "role_names": created_roles,
                    "actions_taken": actions_taken
                })

            return Result.ok({
                "template_name": template.name,
                "template_type": template.template_type.value,
                "roles_created": len(created_roles),
                "role_names": created_roles,
                "grants_applied": len(applied_grants_details),
                "grant_details": applied_grants_details,
                "actions_taken": actions_taken,
                "status": "Template deployed successfully",
            })

        except AppError as e:
            msg = f"Template deployment failed: {str(e)}"
            if self.audit:
                self.audit.log_failure("DEPLOY_TEMPLATE", template.name, [msg])
            return Result.fail([msg])

    def _deploy_roles(
        self,
        template: RBACTemplate,
        existing_provider_roles: set[str],
        created_roles: list[str],
        actions_taken: list[str],
    ) -> Result[Any] | None:
        """Create every template role; return a failed Result on the first error."""
        for template_role in template.roles:
            try:
                self._deploy_role(
                    template_role, existing_provider_roles, created_roles, actions_taken
                )
            except AppError as e:
                msg = f"Failed to process role {template_role.name}: {str(e)}"
                if self.audit:
                    self.audit.log_failure("DEPLOY_TEMPLATE_ROLE", template.name, [msg])
                return Result.fail([msg])
        return None

    def _deploy_role(
        self,
        template_role: TemplateRole,
        existing_provider_roles: set[str],
        created_roles: list[str],
        actions_taken: list[str],
    ) -> None:
        """Register metadata for one template role and create it in the provider if missing."""
        role_name_up = template_role.name.upper()

        # Ensure it's in the metadata table first so the app knows about it
        existing_meta = self.role_repo.find_by_name(role_name_up)
        if not existing_meta:
            actions_taken.append(f"Registering metadata for {role_name_up}")
            # DTO uses names from the template which should match our naming logic
            self.role_repo.save(RoleDefinitionDTO(
                role_name=role_name_up,
                role_scope=template_role.scope,
                database_name=template_role.database_name,
                schema_name=template_role.schema_name,
                business_owner=template_role.business_owner,
                is_bespoke=template_role.is_bespoke,
                is_enabled=True
            ))

        # Create in Snowflake directly if missing
        if role_name_up in existing_provider_roles:
            actions_taken.append(f"Skipping existing role: {role_name_up}")
            return
        if not self.executor:
            raise TemplateDeploymentError("No Snowflake executor available")
        actions_taken.append(f"Deploying {role_name_up}")
        success = self.executor.create_account_role(
            role_name=role_name_up,
            comment=template_role.description
        )
        if not success:
            raise TemplateDeploymentError(
                f"Failed to create role in Snowflake: {role_name_up}"
            )
        created_roles.append(role_name_up)
        # Add to local set so children can grant to it in the same run
        existing_provider_roles.add(role_name_up)

    def _apply_grants(
        self,
        template: RBACTemplate,
        existing_provider_roles: set[str],
        applied_grants_details: list[str],
        actions_taken: list[str],
    ) -> Result[Any] | None:
        """Apply every template grant; return a failed Result on the first error."""
        # Pre-fetch existing hierarchy to avoid duplicate grants
        actual_hierarchy = self.executor.get_actual_role_hierarchy() if self.executor else {}
        # Flatten to set of (PARENT, CHILD) tuples for fast lookup (uppercase)
        existing_grants_in_sf = set()
        for parent, children in actual_hierarchy.items():
            for child in children:
                existing_grants_in_sf.add((parent.upper(), child.upper()))

        for grant in template.grants:
            try:
                self._apply_grant(
                    grant,
                    existing_provider_roles,
                    existing_grants_in_sf,
                    applied_grants_details,
                    actions_taken,
                )
            except AppError as e:
                msg = f"Failed to apply grant: {str(e)}"
                if self.audit:
                    self.audit.log_failure("DEPLOY_TEMPLATE_GRANT", template.name, [msg])
                return Result.fail([msg])
        return None

    def _apply_grant(
        self,
        grant: TemplateGrant,
        existing_provider_roles: set[str],
        existing_grants_in_sf: set[tuple[str, str]],
        applied_grants_details: list[str],
        actions_taken: list[str],
    ) -> None:
        """Validate and apply one grant in the provider, then update child role metadata."""
        p_name = grant.parent_role_name.upper()
        c_name = grant.child_role_name.upper()

        logger.info("Checking grant: %s -> '%s'", c_name, p_name)

        # SYSTEM ROLE EXCEPTION: If the parent is a standard Snowflake role,
        # we do NOT check for its existence in our local tracking.
        is_system_parent = p_name in [
            "SYSADMIN",
            "SECURITYADMIN",
            "ACCOUNTADMIN",
            "USERADMIN",
            "ORGADMIN",
            "PUBLIC"
        ]

        # Verify roles exist in Snowflake for validation
        child_exists = c_name in existing_provider_roles
        parent_exists = is_system_parent or p_name in existing_provider_roles

        if not child_exists:
            logger.error('❌ Grant child not found: %s', c_name)
            raise TemplateDeploymentError(f"Grant child not found: {c_name}")
        if not parent_exists:
            # Log the debug info to help troubleshoot
            logger.error(
                "❌ Template grant failed: Parent '%s' not found. " \
                "is_system: %s. Roles count: %s",
                p_name, is_system_parent, len(existing_provider_roles))
            raise TemplateDeploymentError(f"Grant parent not found: {p_name}")
        # Only apply if it doesn't already exist
        if (p_name, c_name) in existing_grants_in_sf:
            actions_taken.append(f"Skipping existing grant: {c_name} → {p_name}")
        # Apply grant in Snowflake
        elif self.executor:
            success = self.executor.grant_role_to_role(
                parent_role=p_name,
                child_role=c_name,
            )
            if not success:
                msg = f"Failed to grant {c_name} to {p_name} in Snowflake"
                logger.error('❌ %s', msg)
                raise TemplateDeploymentError(msg)
            applied_grants_details.append(f"{c_name} -> {p_name}")
            actions_taken.append(f"Applying grant: {c_name} → {p_name}")
            # Update local set to avoid duplicates if template has circularity
            existing_grants_in_sf.add((p_name, c_name))

        self._update_child_parent_metadata(c_name, p_name)

    def _find_role_metadata(self, role_name_up: str) -> RoleDefinitionDTO | None:
        """Find role metadata by exact name, falling back to a case-insensitive scan."""
        child_meta = self.role_repo.find_by_name(role_name_up)
        if child_meta:
            return child_meta
        for m in self.role_repo.find_all():
            if m.role_name.upper() == role_name_up:
                return m
        return None

    def _update_child_parent_metadata(self, c_name: str, p_name: str) -> None:
        """Update metadata: set parent_role_name for the child role."""
        child_meta = self._find_role_metadata(c_name)
        if not child_meta:
            return

        # Only update if the parent is NOT a system role or if
        # we don't have a parent yet
        # In the case of multiple parents,
        # the metadata table only stores one 'primary' parent.
        # We prefer the one that isn't METADATA if it's currently METADATA.
        is_current_parent_metadata = (
            child_meta.parent_role_name or "").upper() == "METADATA"

        if (not child_meta.parent_role_name or
                is_current_parent_metadata or p_name != "METADATA"):
            updated_role = RoleDefinitionDTO(
                role_name=child_meta.role_name,
                role_scope=child_meta.role_scope,
                access_level=child_meta.access_level,
                database_name=child_meta.database_name,
                schema_name=child_meta.schema_name,
                parent_role_name=p_name,
                is_bespoke=child_meta.is_bespoke,
                business_owner=child_meta.business_owner,
                is_enabled=child_meta.is_enabled
            )
            self.role_repo.save(updated_role)

    def get_deployment_preview(self, template: RBACTemplate) -> dict[str, Any]:
        """
        Get a preview of what will be deployed without actually deploying.
        Useful for confirming before executing.
        """
        # Get actual state for comparison
        actual_provider_roles = self.executor.get_provider_roles() if self.executor else []
        existing_roles = {r.upper() for r in actual_provider_roles}
        managed_roles = {role.role_name.upper() for role in self.role_repo.find_all()}
        unmanaged_roles = sorted(existing_roles - managed_roles - SYSTEM_ROLE_NAMES)

        actual_hierarchy = self.executor.get_actual_role_hierarchy() if self.executor else {}
        existing_grants = set()
        for parent, children in actual_hierarchy.items():
            for child in children:
                existing_grants.add((parent.upper(), child.upper()))

        roles_to_create = []
        for r in template.roles:
            if r.name.upper() not in existing_roles:
                roles_to_create.append({
                    "name": r.name,
                    "scope": r.scope,
                    "description": r.description,
                    "owner": r.business_owner,
                })

        grants_to_apply = []
        for g in template.grants:
            if (g.parent_role_name.upper(), g.child_role_name.upper()) not in existing_grants:
                grants_to_apply.append({
                    "parent": g.parent_role_name,
                    "child": g.child_role_name,
                    "reason": g.description,
                })

        return {
            "template_name": template.name,
            "template_type": template.template_type.value,
            "description": template.description,
            "roles_to_create": roles_to_create,
            "grants_to_apply": grants_to_apply,
            "total_roles": len(roles_to_create),
            "total_grants": len(grants_to_apply),
            "use_cases": template.use_cases,
            "unmanaged_roles_count": len(unmanaged_roles),
            "migration_redirect_recommended": len(unmanaged_roles) > MIGRATION_ROUTING_THRESHOLD,
        }

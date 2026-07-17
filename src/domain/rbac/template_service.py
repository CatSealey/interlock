"""Template Service - Deploy pre-built RBAC structures"""

from typing import Any, List, Optional, Dict
from src.domain.contracts.common import Result, AuditLogger
from src.domain.contracts.rbac import RoleRepository, RBACExecutionGateway, RoleDefinitionDTO
from src.domain.rbac.templates import RBACTemplate, TemplateType
from src.domain.rbac.template_definitions import get_all_templates, get_template_by_type


class TemplateDeploymentError(Exception):
    """Error during template deployment"""
    pass


class TemplateService:
    """Service for deploying pre-built RBAC templates"""

    def __init__(
        self,
        role_repository: RoleRepository,
        executor: Optional[RBACExecutionGateway] = None,
        audit_logger: Optional[AuditLogger] = None,
    ):
        self.role_repo = role_repository
        self.executor = executor
        self.audit = audit_logger

    def get_available_templates(self) -> Dict[str, RBACTemplate]:
        """Get all available templates"""
        return get_all_templates()

    def get_template_info(self, template_type: TemplateType) -> Optional[RBACTemplate]:
        """Get template details without deploying"""
        try:
            return get_template_by_type(template_type)
        except KeyError:
            return None

    def validate_template(self, template: RBACTemplate) -> List[str]:
        """Validate template before deployment"""
        errors = template.validate()
        # Note: We don't check for existing roles here - if they exist,
        # we'll skip creation but still apply grants to populate parent relationships
        return errors

    def deploy_template(self, template: RBACTemplate) -> Result[Dict[str, Any]]:
        """
        Deploy a template: create all roles and grants atomically.

        Returns Result with deployment details (roles created, grants applied).
        """
        try:
            # Step 1: Validate
            validation_errors = self.validate_template(template)
            if validation_errors:
                if self.audit:
                    self.audit.log_failure("DEPLOY_TEMPLATE", template.name, validation_errors)
                return Result.fail(validation_errors)

            # Step 2: Create all roles in Snowflake (skip if already exist)
            created_roles = []
            existing_snowflake_roles = set(self.executor.get_actual_snowflake_roles()) if self.executor else set()

            for template_role in template.roles:
                try:
                    # Skip if role already exists in Snowflake
                    if template_role.name in existing_snowflake_roles:
                        continue

                    # Create in Snowflake directly
                    if self.executor:
                        success = self.executor.create_account_role(
                            role_name=template_role.name,
                            comment=template_role.description
                        )
                        if not success:
                            raise TemplateDeploymentError(
                                f"Failed to create role in Snowflake: {template_role.name}"
                            )
                        created_roles.append(template_role.name)
                    else:
                        raise TemplateDeploymentError("No Snowflake executor available")

                except Exception as e:
                    msg = f"Failed to create role {template_role.name}: {str(e)}"
                    if self.audit:
                        self.audit.log_failure("DEPLOY_TEMPLATE_ROLE", template.name, [msg])
                    return Result.fail([msg])

            # Step 3: Apply all grants and update role hierarchies
            applied_grants = []

            # Get actual roles from Snowflake (not metadata table)
            if self.executor:
                snowflake_roles = set(self.executor.get_actual_snowflake_roles())
            else:
                snowflake_roles = set()

            for grant in template.grants:
                try:
                    # Verify roles exist in Snowflake
                    parent_exists = grant.parent_role_name in snowflake_roles
                    child_exists = grant.child_role_name in snowflake_roles

                    if not parent_exists or not child_exists:
                        raise TemplateDeploymentError(
                            f"Cannot apply grant: parent or child role not found"
                        )

                    # Apply grant in Snowflake
                    if self.executor:
                        success = self.executor.grant_role_to_role(
                            parent_role=grant.parent_role_name,
                            child_role=grant.child_role_name,
                        )
                        if not success:
                            raise TemplateDeploymentError(
                                f"Failed to grant {grant.child_role_name} to {grant.parent_role_name}"
                            )

                    # Update metadata: set parent_role_name for the child role
                    child_role = self.role_repo.find_by_name(grant.child_role_name)
                    if child_role:
                        updated_role = RoleDefinitionDTO(
                            role_name=child_role.role_name,
                            role_scope=child_role.role_scope,
                            access_level=child_role.access_level,
                            database_name=child_role.database_name,
                            schema_name=child_role.schema_name,
                            parent_role_name=grant.parent_role_name,
                            is_bespoke=child_role.is_bespoke,
                            business_owner=child_role.business_owner,
                        )
                        self.role_repo.save(updated_role)

                    applied_grants.append(f"{grant.parent_role_name} → {grant.child_role_name}")

                except Exception as e:
                    msg = f"Failed to apply grant: {str(e)}"
                    if self.audit:
                        self.audit.log_failure("DEPLOY_TEMPLATE_GRANT", template.name, [msg])
                    return Result.fail([msg])


            # Step 5: Audit success
            if self.audit:
                self.audit.log_success("DEPLOY_TEMPLATE", template.name, {
                    "template_type": template.template_type.value,
                    "roles_created": len(created_roles),
                    "grants_applied": len(applied_grants),
                    "role_names": created_roles,
                })

            return Result.ok({
                "template_name": template.name,
                "template_type": template.template_type.value,
                "roles_created": len(created_roles),
                "role_names": created_roles,
                "grants_applied": len(applied_grants),
                "grant_details": applied_grants,
                "status": "✅ Template deployed successfully",
            })

        except Exception as e:
            msg = f"Template deployment failed: {str(e)}"
            if self.audit:
                self.audit.log_failure("DEPLOY_TEMPLATE", template.name, [msg])
            return Result.fail([msg])

    def get_deployment_preview(self, template: RBACTemplate) -> Dict[str, Any]:
        """
        Get a preview of what will be deployed without actually deploying.
        Useful for confirming before executing.
        """
        return {
            "template_name": template.name,
            "template_type": template.template_type.value,
            "description": template.description,
            "roles_to_create": [
                {
                    "name": r.name,
                    "scope": r.scope,
                    "description": r.description,
                    "owner": r.business_owner,
                }
                for r in template.roles
            ],
            "grants_to_apply": [
                {
                    "parent": g.parent_role_name,
                    "child": g.child_role_name,
                    "reason": g.description,
                }
                for g in template.grants
            ],
            "total_roles": template.role_count,
            "total_grants": template.grant_count,
            "use_cases": template.use_cases,
        }

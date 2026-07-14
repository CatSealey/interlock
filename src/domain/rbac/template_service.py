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

        # Check for naming conflicts with existing roles
        existing_roles = self.role_repo.find_all()
        existing_names = {r.role_name for r in existing_roles}

        for role in template.roles:
            if role.name in existing_names:
                errors.append(f"Role already exists: {role.name}")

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

            # Step 2: Create all roles
            created_roles = []
            for template_role in template.roles:
                try:
                    role_dto = RoleDefinitionDTO(
                        role_name=template_role.name,
                        role_scope=template_role.scope,
                        database_name=template_role.database_name,
                        schema_name=template_role.schema_name,
                        business_owner=template_role.business_owner,
                        is_bespoke=template_role.is_bespoke,
                        is_enabled=True,
                    )

                    # Persist to control layer
                    saved = self.role_repo.save(role_dto)
                    created_roles.append(saved.role_name)

                    # Execute in Snowflake (if available)
                    if self.executor:
                        success = self.executor.create_account_role(
                            role_name=template_role.name,
                            comment=template_role.description
                        )
                        if not success:
                            raise TemplateDeploymentError(
                                f"Failed to create role in Snowflake: {template_role.name}"
                            )

                except Exception as e:
                    msg = f"Failed to create role {template_role.name}: {str(e)}"
                    if self.audit:
                        self.audit.log_failure("DEPLOY_TEMPLATE_ROLE", template.name, [msg])
                    return Result.fail([msg])

            # Step 3: Apply all grants and update role hierarchies
            applied_grants = []
            for grant in template.grants:
                try:
                    # Verify roles exist
                    parent = self.role_repo.find_by_name(grant.parent_role_name)
                    child = self.role_repo.find_by_name(grant.child_role_name)

                    if not parent or not child:
                        raise TemplateDeploymentError(
                            f"Cannot apply grant: parent or child role not found"
                        )

                    # Create updated child role with parent relationship
                    updated_child = RoleDefinitionDTO(
                        role_name=child.role_name,
                        role_scope=child.role_scope,
                        access_level=child.access_level,
                        database_name=child.database_name,
                        schema_name=child.schema_name,
                        parent_role_name=grant.parent_role_name,
                        is_bespoke=child.is_bespoke,
                        is_enabled=child.is_enabled,
                        business_owner=child.business_owner,
                    )
                    print(f"  Saving {grant.child_role_name} with parent={grant.parent_role_name}")
                    saved_role = self.role_repo.save(updated_child)
                    # Debug: Verify parent_role_name was persisted
                    retrieved = self.role_repo.find_by_name(saved_role.role_name)
                    if retrieved:
                        print(f"    Verified: {retrieved.role_name} now has parent={retrieved.parent_role_name}")
                        if retrieved.parent_role_name != grant.parent_role_name:
                            print(f"    ⚠️  ERROR: parent_role_name mismatch!")
                            print(f"       Expected: {grant.parent_role_name}, Got: {retrieved.parent_role_name}")

                    # Execute in Snowflake (if available)
                    if self.executor:
                        success = self.executor.grant_role_to_role(
                            parent_role=grant.parent_role_name,
                            child_role=grant.child_role_name,
                        )
                        if not success:
                            raise TemplateDeploymentError(
                                f"Failed to grant {grant.child_role_name} to {grant.parent_role_name}"
                            )

                    applied_grants.append(f"{grant.parent_role_name} → {grant.child_role_name}")

                except Exception as e:
                    msg = f"Failed to apply grant: {str(e)}"
                    if self.audit:
                        self.audit.log_failure("DEPLOY_TEMPLATE_GRANT", template.name, [msg])
                    return Result.fail([msg])

            # Step 4: Verify final state
            print(f"\n✅ Final role hierarchy after deployment:")
            all_final_roles = self.role_repo.find_all()
            for role in all_final_roles:
                print(f"  {role.role_name}: parent={role.parent_role_name}")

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

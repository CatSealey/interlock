"""RBAC Use Cases - Application-level orchestration"""

import logging
from dataclasses import dataclass
from typing import Any, Protocol

from src.domain.rbac.contracts import RoleBindingDTO, RoleDefinitionDTO
from src.domain.rbac.offboarding import OffboardingService
from src.domain.rbac.services import RBACService
from src.domain.rbac.templates import TemplateType

logger = logging.getLogger(__name__)


class TemplateDeploymentService(Protocol):
    """Capabilities required by template deployment use cases."""

    def get_template_info(self, template_type: TemplateType, /) -> Any:
        """Get template information for the specified template type."""
        raise NotImplementedError
    def get_deployment_preview(self, template: Any, /) -> dict[str, Any]:
        """Get a preview of the deployment for the specified template."""
        raise NotImplementedError
    def deploy_template(self, template: Any, /) -> Any:
        """Deploy the specified template."""
        raise NotImplementedError
    def get_available_templates(self) -> dict[str, Any]:
        """Get a list of available templates."""
        raise NotImplementedError


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass
class CreateRoleRequest:
    """DTO for create role request"""
    role_name: str
    role_scope: str
    access_level: str | None = None
    database_name: str | None = None
    schema_name: str | None = None
    parent_role_name: str | None = None
    is_bespoke: bool = False
    business_owner: str | None = None
    business_justification: str | None = None
    review_frequency_days: int = 90


@dataclass
class CreateRoleResponse:
    """DTO for create role response"""
    success: bool
    role: RoleDefinitionDTO | None = None
    errors: list[str] | None = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class GrantRoleRequest:
    """DTO for grant role request"""
    role_name: str
    grantee_type: str  # USER or ROLE
    grantee_name: str
    binding_reason: str | None = None
    is_exception: bool = False
    approved_by: str | None = None


@dataclass
class GrantRoleResponse:
    """DTO for grant role response"""
    success: bool
    binding: RoleBindingDTO | None = None
    errors: list[str] | None = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


# ============================================================================
# USE CASES
# ============================================================================

class CreateRoleUseCase:
    """Use case for creating a role"""

    def __init__(self, rbac_service: RBACService) -> None:
        """Initialize the component."""
        self.rbac_service = rbac_service

    def execute(self, request: CreateRoleRequest) -> CreateRoleResponse:
        """Execute role creation"""
        try:
            # Validate request
            if not request.role_name:
                return CreateRoleResponse(success=False, errors=["Role name required"])

            # Create DTO
            role_dto = RoleDefinitionDTO(
                role_name=request.role_name,
                role_scope=request.role_scope,
                access_level=request.access_level,
                database_name=request.database_name,
                schema_name=request.schema_name,
                parent_role_name=request.parent_role_name,
                is_bespoke=request.is_bespoke,
                business_owner=request.business_owner,
                business_justification=request.business_justification,
                review_frequency_days=request.review_frequency_days,
            )

            # Execute business logic
            result = self.rbac_service.create_role(role_dto)

            if result.is_success():
                return CreateRoleResponse(
                    success=True,
                    role=result.value,
                )
            else:
                return CreateRoleResponse(
                    success=False,
                    errors=result.errors,
                )

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            return CreateRoleResponse(
                success=False,
                errors=[f"Unexpected error: {error}"],
            )


class GrantRoleUseCase:
    """Use case for granting a role"""

    def __init__(self, rbac_service: RBACService) -> None:
        """Initialize the component."""
        self.rbac_service = rbac_service

    def execute(self, request: GrantRoleRequest) -> GrantRoleResponse:
        """Execute role grant"""
        try:
            # Validate request
            if not request.role_name or not request.grantee_name:
                return GrantRoleResponse(
                    success=False,
                    errors=["Role name and grantee name required"],
                )

            # Create DTO
            binding_dto = RoleBindingDTO(
                role_name=request.role_name,
                grantee_type=request.grantee_type,
                grantee_name=request.grantee_name,
                binding_reason=request.binding_reason,
                is_exception=request.is_exception,
                approved_by=request.approved_by,
            )

            # Execute business logic
            result = self.rbac_service.grant_role(binding_dto)

            if result.is_success():
                return GrantRoleResponse(
                    success=True,
                    binding=result.value,
                )
            else:
                return GrantRoleResponse(
                    success=False,
                    errors=result.errors,
                )

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            return GrantRoleResponse(
                success=False,
                errors=[f"Unexpected error: {error}"],
            )


class RevokeRoleUseCase:
    """Use case for revoking a role"""

    def __init__(self, rbac_service: RBACService) -> None:
        """Initialize the component."""
        self.rbac_service = rbac_service

    def execute(self, role_name: str, grantee_name: str) -> GrantRoleResponse:
        """Execute role revocation"""
        try:
            if not role_name or not grantee_name:
                return GrantRoleResponse(
                    success=False,
                    errors=["Role name and grantee name required"],
                )

            result = self.rbac_service.revoke_role(role_name, grantee_name)

            if result.is_success():
                return GrantRoleResponse(success=True)
            else:
                return GrantRoleResponse(
                    success=False,
                    errors=result.errors,
                )

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            return GrantRoleResponse(
                success=False,
                errors=[f"Unexpected error: {error}"],
            )


# ============================================================================
# OFFBOARDING USE CASES
# ============================================================================

@dataclass
class OffboardUserRequest:
    """DTO for offboard user request"""
    user_name: str
    grace_period_days: int = 0
    reason: str = ""


@dataclass
class OffboardUserResponse:
    """DTO for offboard user response"""
    success: bool
    user_name: str | None = None
    revoked_count: int = 0
    scheduled_count: int = 0
    revocation_date: str | None = None
    grace_period_days: int = 0
    errors: list[str] | None = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


class OffboardUserUseCase:
    """Use case for offboarding a user"""

    def __init__(self, offboarding_service: OffboardingService) -> None:
        """Initialize the component."""
        self.offboarding_service = offboarding_service

    def execute(self, request: OffboardUserRequest) -> OffboardUserResponse:
        """Execute user offboarding"""
        try:
            if not request.user_name:
                return OffboardUserResponse(
                    success=False,
                    errors=["User name required"],
                )

            result = self.offboarding_service.offboard_user(
                user_name=request.user_name,
                grace_period_days=request.grace_period_days,
                reason=request.reason,
            )

            if result.is_success():
                data = result.value or {}
                return OffboardUserResponse(
                    success=True,
                    user_name=data.get("user_name"),
                    revoked_count=data.get("revoked_count", 0),
                    scheduled_count=data.get("scheduled_count", 0),
                    revocation_date=data.get("revocation_date"),
                    grace_period_days=data.get("grace_period_days", 0),
                )
            else:
                return OffboardUserResponse(
                    success=False,
                    errors=result.errors,
                )

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            return OffboardUserResponse(
                success=False,
                errors=[f"Unexpected error: {error}"],
            )


# ============================================================================
# TEMPLATE DEPLOYMENT USE CASES
# ============================================================================

@dataclass
class DeployTemplateRequest:
    """DTO for template deployment request"""
    template_type: str
    resolution_strategy: str = "MERGE_AND_APPEND"
    confirmation_text: str | None = None
    requires_mfa: bool = False
    approval_ready: bool = False


@dataclass
class DeployTemplateResponse:
    """DTO for template deployment response"""
    success: bool
    template_name: str | None = None
    roles_created: int = 0
    grants_applied: int = 0
    role_names: list[str] | None = None
    actions_taken: list[str] | None = None
    dry_run: bool = False
    unmanaged_roles_count: int = 0
    migration_redirect_recommended: bool = False
    errors: list[str] | None = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


class DeployTemplateUseCase:
    """Use case for deploying RBAC templates"""

    def __init__(self, template_service: TemplateDeploymentService) -> None:
        """Initialize the component."""
        self.template_service = template_service

    def get_available_templates(self) -> dict[str, Any]:
        """Get all available templates with descriptions"""
        templates = self.template_service.get_available_templates()
        return {
            template_type: {
                "name": template.name,
                "description": template.description,
                "documentation": template.documentation,
                "role_count": template.role_count,
                "grant_count": template.grant_count,
                "use_cases": template.use_cases,
            }
            for template_type, template in templates.items()
        }

    def get_deployment_preview(self, template_type: str) -> dict[str, Any] | None:
        """Get preview of what will be deployed"""
        try:
            template_enum = TemplateType(template_type)
            template = self.template_service.get_template_info(template_enum)
            if template:
                return self.template_service.get_deployment_preview(template)
        except (ValueError, KeyError):
            pass
        return None

    def _dry_run_response(self, template: Any) -> DeployTemplateResponse:
        """Build the dry-run response from the deployment preview."""
        preview = self.template_service.get_deployment_preview(template)
        actions = [
            *(f"CREATE ROLE {role['name']}" for role in preview["roles_to_create"]),
            *(
                f"GRANT ROLE {grant['child']} TO ROLE {grant['parent']}"
                for grant in preview["grants_to_apply"]),
        ]
        return DeployTemplateResponse(
            success=True,
            template_name=preview["template_name"],
            roles_created=preview["total_roles"],
            grants_applied=preview["total_grants"],
            actions_taken=actions,
            dry_run=True,
            unmanaged_roles_count=preview["unmanaged_roles_count"],
            migration_redirect_recommended=preview["migration_redirect_recommended"],
        )

    @staticmethod
    def _strategy_errors(request: DeployTemplateRequest) -> list[str] | None:
        """Return errors for the first failing resolution-strategy check, if any."""
        if request.resolution_strategy in {"TAKEOVER_AND_ALIGN", "CLEAN_SLATE"}:
            if request.resolution_strategy == "CLEAN_SLATE" and (
                request.confirmation_text is None or
                request.confirmation_text.strip() != "CONFIRM DESTRUCTIVE OVERWRITE"
            ):
                return [
                    "Clean Slate requires the exact "
                    "confirmation text 'CONFIRM DESTRUCTIVE OVERWRITE'."
                ]

            if not request.approval_ready or not request.requires_mfa:
                return [
                    f"Resolution strategy '{request.resolution_strategy}' requires "
                    "the approval workflow, verified MFA, and a "
                    "ready approval quorum before execution."
                ]

        if request.resolution_strategy not in {
            "MERGE_AND_APPEND", "TAKEOVER_AND_ALIGN", "CLEAN_SLATE", "DRY_RUN_AUDIT"}:
            return [
                f"Resolution strategy '{request.resolution_strategy}' requires "
                "the approval workflow and is not available for direct deployment."
            ]
        return None

    def _deploy_response(self, template: Any) -> DeployTemplateResponse:
        """Deploy the template and map the service result to a response."""
        result = self.template_service.deploy_template(template)

        if result.is_success():
            data = result.value or {}
            return DeployTemplateResponse(
                success=True,
                template_name=data.get("template_name"),
                roles_created=data.get("roles_created", 0),
                grants_applied=data.get("grants_applied", 0),
                role_names=data.get("role_names"),
                actions_taken=data.get("actions_taken"),
            )
        logger.error('❌ Deployment failed in Service: %s', result.errors)
        return DeployTemplateResponse(
            success=False,
            errors=result.errors,
        )

    def execute(self, request: DeployTemplateRequest) -> DeployTemplateResponse:
        """Execute template deployment"""
        try:
            logger.info('🚀 Execute DeployTemplate: %s', request.template_type)
            if not request.template_type:
                return DeployTemplateResponse(
                    success=False,
                    errors=["Template type required"],
                )

            # Get template
            try:
                template_enum = TemplateType(request.template_type)
            except ValueError:
                return DeployTemplateResponse(
                    success=False,
                    errors=[f"Unknown template type: {request.template_type}"],
                )

            template = self.template_service.get_template_info(template_enum)
            if not template:
                return DeployTemplateResponse(
                    success=False,
                    errors=[f"Template not found: {request.template_type}"],
                )

            if request.resolution_strategy == "DRY_RUN_AUDIT":
                return self._dry_run_response(template)

            strategy_errors = self._strategy_errors(request)
            if strategy_errors:
                return DeployTemplateResponse(success=False, errors=strategy_errors)

            return self._deploy_response(template)

        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            return DeployTemplateResponse(
                success=False,
                errors=[f"Unexpected error: {error}"],
            )

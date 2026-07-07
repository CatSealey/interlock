"""RBAC Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO
from src.domain.rbac.services import RBACService
from src.domain.rbac.offboarding import OffboardingService


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass
class CreateRoleRequest:
    """DTO for create role request"""
    role_name: str
    role_scope: str
    access_level: Optional[str] = None
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    parent_role_name: Optional[str] = None
    is_bespoke: bool = False
    business_owner: Optional[str] = None


@dataclass
class CreateRoleResponse:
    """DTO for create role response"""
    success: bool
    role: Optional[RoleDefinitionDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        return " | ".join(self.errors or [])


@dataclass
class GrantRoleRequest:
    """DTO for grant role request"""
    role_name: str
    grantee_type: str  # USER or ROLE
    grantee_name: str
    binding_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None


@dataclass
class GrantRoleResponse:
    """DTO for grant role response"""
    success: bool
    binding: Optional[RoleBindingDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        return " | ".join(self.errors or [])


# ============================================================================
# USE CASES
# ============================================================================

class CreateRoleUseCase:
    """Use case for creating a role"""

    def __init__(self, rbac_service: RBACService) -> None:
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

        except Exception as e:
            return CreateRoleResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )


class GrantRoleUseCase:
    """Use case for granting a role"""

    def __init__(self, rbac_service: RBACService) -> None:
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

        except Exception as e:
            return GrantRoleResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )


class RevokeRoleUseCase:
    """Use case for revoking a role"""

    def __init__(self, rbac_service: RBACService) -> None:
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

        except Exception as e:
            return GrantRoleResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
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
    user_name: Optional[str] = None
    revoked_count: int = 0
    scheduled_count: int = 0
    revocation_date: Optional[str] = None
    grace_period_days: int = 0
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        return " | ".join(self.errors or [])


class OffboardUserUseCase:
    """Use case for offboarding a user"""

    def __init__(self, offboarding_service: OffboardingService) -> None:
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
                data = result.value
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

        except Exception as e:
            return OffboardUserResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )

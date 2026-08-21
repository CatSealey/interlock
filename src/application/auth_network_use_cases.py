"""Auth/Network Security Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List
from src.domain.auth_network.contracts import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceValidationDTO,
    ComplianceRuleDTO,
)
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.core.exceptions import AppError


# ============================================================================
# REQUEST/RESPONSE DTOs
# ============================================================================

@dataclass
class CreateNetworkPolicyRequest:
    """DTO for create network policy request"""
    policy_name: str
    policy_type: str
    description: Optional[str] = None
    ip_whitelist_entries: Optional[List[str]] = None
    vpc_rules: Optional[List[str]] = None
    created_by: Optional[str] = None


@dataclass
class CreateNetworkPolicyResponse:
    """DTO for create network policy response"""
    success: bool
    policy: Optional[NetworkPolicyDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class CreateAuthenticationPolicyRequest:
    """DTO for create authentication policy request"""
    policy_name: str
    description: Optional[str] = None
    requires_mfa: bool = False
    requires_sso: bool = False
    ip_restricted: bool = False
    allowed_auth_methods: Optional[List[str]] = None
    created_by: Optional[str] = None


@dataclass
class CreateAuthenticationPolicyResponse:
    """DTO for create authentication policy response"""
    success: bool
    policy: Optional[AuthenticationPolicyDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class ValidateComplianceRequest:
    """DTO for compliance validation request"""
    framework: str
    policies: List[str]


@dataclass
class ValidateComplianceResponse:
    """DTO for compliance validation response"""
    success: bool
    validation: Optional[ComplianceValidationDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class GetComplianceRulesRequest:
    """DTO for get compliance rules request"""
    framework: str


@dataclass
class GetComplianceRulesResponse:
    """DTO for get compliance rules response"""
    success: bool
    rules: Optional[List[ComplianceRuleDTO]] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


# ============================================================================
# USE CASES
# ============================================================================

class CreateNetworkPolicyUseCase:
    """Use case for creating a network security policy"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: CreateNetworkPolicyRequest
    ) -> CreateNetworkPolicyResponse:
        """Execute network policy creation"""
        try:
            # Validate request
            if not request.policy_name:
                return CreateNetworkPolicyResponse(
                    success=False,
                    errors=["Policy name required"]
                )

            if not request.policy_type:
                return CreateNetworkPolicyResponse(
                    success=False,
                    errors=["Policy type required"]
                )

            # Create DTO
            policy_dto = NetworkPolicyDTO(
                policy_id=f"netpol_{request.policy_name.lower().replace(' ', '_')}",
                policy_name=request.policy_name,
                policy_type=request.policy_type,
                description=request.description,
                ip_whitelist_entries=request.ip_whitelist_entries or [],
                vpc_rules=request.vpc_rules or [],
                created_by=request.created_by,
            )

            # Execute business logic
            result = self.service.create_network_policy(policy_dto)

            if result.is_success():
                return CreateNetworkPolicyResponse(
                    success=True,
                    policy=result.value,
                )
            else:
                return CreateNetworkPolicyResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return CreateNetworkPolicyResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


class CreateAuthenticationPolicyUseCase:
    """Use case for creating an authentication policy"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: CreateAuthenticationPolicyRequest
    ) -> CreateAuthenticationPolicyResponse:
        """Execute authentication policy creation"""
        try:
            # Validate request
            if not request.policy_name:
                return CreateAuthenticationPolicyResponse(
                    success=False,
                    errors=["Policy name required"]
                )

            if not request.allowed_auth_methods:
                return CreateAuthenticationPolicyResponse(
                    success=False,
                    errors=["At least one authentication method required"]
                )

            # Create DTO
            policy_dto = AuthenticationPolicyDTO(
                policy_id=f"authpol_{request.policy_name.lower().replace(' ', '_')}",
                policy_name=request.policy_name,
                description=request.description,
                requires_mfa=request.requires_mfa,
                requires_sso=request.requires_sso,
                ip_restricted=request.ip_restricted,
                allowed_auth_methods=request.allowed_auth_methods,
                created_by=request.created_by,
            )

            # Execute business logic
            result = self.service.create_authentication_policy(policy_dto)

            if result.is_success():
                return CreateAuthenticationPolicyResponse(
                    success=True,
                    policy=result.value,
                )
            else:
                return CreateAuthenticationPolicyResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return CreateAuthenticationPolicyResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


class ValidateComplianceUseCase:
    """Use case for validating compliance against a framework"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: ValidateComplianceRequest
    ) -> ValidateComplianceResponse:
        """Execute compliance validation"""
        try:
            # Validate request
            if not request.framework:
                return ValidateComplianceResponse(
                    success=False,
                    errors=["Compliance framework required"]
                )

            if not request.policies:
                return ValidateComplianceResponse(
                    success=False,
                    errors=["At least one policy required for validation"]
                )

            # Execute business logic
            result = self.service.validate_compliance(request.framework, request.policies)

            if result.is_success():
                return ValidateComplianceResponse(
                    success=True,
                    validation=result.value,
                )
            else:
                return ValidateComplianceResponse(
                    success=False,
                    errors=result.errors,
                )

        except AppError as e:
            return ValidateComplianceResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )


class GetComplianceRulesUseCase:
    """Use case for retrieving compliance rules for a framework"""

    def __init__(self, service: AuthNetworkSecurityService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: GetComplianceRulesRequest
    ) -> GetComplianceRulesResponse:
        """Execute compliance rules retrieval"""
        try:
            # Validate request
            if not request.framework:
                return GetComplianceRulesResponse(
                    success=False,
                    errors=["Compliance framework required"]
                )

            # Execute business logic
            rules = self.service.get_compliance_rules(request.framework)

            return GetComplianceRulesResponse(
                success=True,
                rules=rules,
            )

        except AppError as e:
            return GetComplianceRulesResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"]
            )

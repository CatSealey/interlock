"""Auth/Network Security Service - Business logic orchestration"""

from typing import List, Optional, cast
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    ComplianceValidationDTO,
    AuthNetworkSecurityRepository,
    AuthNetworkValidator,
)
from src.domain.core.exceptions import AppError


class AuthNetworkSecurityService:
    """
    Service for Authentication/Network Security operations.

    Single Responsibility: Orchestrate Auth/Network security business logic
    """

    def __init__(
        self,
        policy_repository: AuthNetworkSecurityRepository,
        validator: AuthNetworkValidator,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.policy_repo = policy_repository
        self.validator = validator
        self.audit = audit_logger

    # ============================================================================
    # NETWORK POLICY MANAGEMENT
    # ============================================================================

    def create_network_policy(
        self, policy_dto: NetworkPolicyDTO
    ) -> Result[NetworkPolicyDTO]:
        """
        Create new network security policy with validation.

        Flow:
        1. Validate business rules
        2. Persist policy
        3. Audit log action
        """
        # Step 1: Validate
        errors = self.validator.validate_network_policy(policy_dto)
        if errors:
            self.audit.log_failure("CREATE_NETWORK_POLICY", policy_dto.policy_id, errors)
            return Result[NetworkPolicyDTO](success=False, errors=errors)

        # Step 2: Persist
        try:
            saved = cast(NetworkPolicyDTO, self.policy_repo.save(policy_dto))
        except AppError as e:
            error_msg = f"Failed to persist network policy: {str(e)}"
            self.audit.log_failure("CREATE_NETWORK_POLICY", policy_dto.policy_id, [error_msg])
            return Result[NetworkPolicyDTO](success=False, errors=[error_msg])

        # Step 3: Audit
        self.audit.log_success(
            "CREATE_NETWORK_POLICY",
            policy_dto.policy_id,
        )
        return Result[NetworkPolicyDTO](success=True, value=saved)

    def get_network_policies(self) -> List[NetworkPolicyDTO]:
        """Retrieve all network security policies"""
        try:
            return self.policy_repo.find_all_network_policies()
        except AppError as e:
            self.audit.log_failure("GET_NETWORK_POLICIES", "all", [str(e)])
            return []

    def get_network_policy(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Retrieve network policy by ID"""
        try:
            return self.policy_repo.find_network_policy_by_id(policy_id)
        except AppError as e:
            self.audit.log_failure("GET_NETWORK_POLICY", policy_id, [str(e)])
            return None

    def delete_network_policy(self, policy_id: str) -> Result[bool]:
        """Delete network security policy"""
        try:
            success = self.policy_repo.delete(policy_id)
            if success:
                self.audit.log_success("DELETE_NETWORK_POLICY", policy_id)
                return Result(success=True, value=True)
            else:
                error_msg = f"Policy {policy_id} not found"
                self.audit.log_failure("DELETE_NETWORK_POLICY", policy_id, [error_msg])
                return Result(success=False, errors=[error_msg])
        except AppError as e:
            error_msg = f"Failed to delete policy: {str(e)}"
            self.audit.log_failure("DELETE_NETWORK_POLICY", policy_id, [error_msg])
            return Result(success=False, errors=[error_msg])

    # ============================================================================
    # AUTHENTICATION POLICY MANAGEMENT
    # ============================================================================

    def create_authentication_policy(
        self, policy_dto: AuthenticationPolicyDTO
    ) -> Result[AuthenticationPolicyDTO]:
        """
        Create new authentication policy with validation.

        Flow:
        1. Validate business rules
        2. Persist policy
        3. Audit log action
        """
        # Step 1: Validate
        errors = self.validator.validate_auth_policy(policy_dto)
        if errors:
            self.audit.log_failure("CREATE_AUTH_POLICY", policy_dto.policy_id, errors)
            return Result[AuthenticationPolicyDTO](success=False, errors=errors)

        # Step 2: Persist
        try:
            saved = cast(AuthenticationPolicyDTO, self.policy_repo.save(policy_dto))
        except AppError as e:
            error_msg = f"Failed to persist authentication policy: {str(e)}"
            self.audit.log_failure("CREATE_AUTH_POLICY", policy_dto.policy_id, [error_msg])
            return Result[AuthenticationPolicyDTO](success=False, errors=[error_msg])

        # Step 3: Audit
        self.audit.log_success(
            "CREATE_AUTH_POLICY",
            policy_dto.policy_id,
        )
        return Result[AuthenticationPolicyDTO](success=True, value=saved)

    def get_authentication_policies(self) -> List[AuthenticationPolicyDTO]:
        """Retrieve all authentication policies"""
        try:
            return self.policy_repo.find_all_authentication_policies()
        except AppError as e:
            self.audit.log_failure("GET_AUTH_POLICIES", "all", [str(e)])
            return []

    def get_authentication_policy(self, policy_id: str) -> Optional[AuthenticationPolicyDTO]:
        """Retrieve authentication policy by ID"""
        try:
            return self.policy_repo.find_authentication_policy_by_id(policy_id)
        except AppError as e:
            self.audit.log_failure("GET_AUTH_POLICY", policy_id, [str(e)])
            return None

    def delete_authentication_policy(self, policy_id: str) -> Result[bool]:
        """Delete authentication policy"""
        try:
            success = self.policy_repo.delete(policy_id)
            if success:
                self.audit.log_success("DELETE_AUTH_POLICY", policy_id)
                return Result(success=True, value=True)
            else:
                error_msg = f"Policy {policy_id} not found"
                self.audit.log_failure("DELETE_AUTH_POLICY", policy_id, [error_msg])
                return Result(success=False, errors=[error_msg])
        except AppError as e:
            error_msg = f"Failed to delete policy: {str(e)}"
            self.audit.log_failure("DELETE_AUTH_POLICY", policy_id, [error_msg])
            return Result(success=False, errors=[error_msg])

    # ============================================================================
    # COMPLIANCE MANAGEMENT
    # ============================================================================

    def validate_compliance(
        self, framework: str, policies: List[str]
    ) -> Result[ComplianceValidationDTO]:
        """
        Validate compliance against specified framework.

        Flow:
        1. Retrieve compliance rules for framework
        2. Check each policy against rules
        3. Calculate compliance score
        4. Audit results
        """
        try:
            # Placeholder for compliance validation logic
            # In production, this would check each policy against rules
            passed_rules: List[str] = policies
            failed_rules: List[str] = []
            compliance_score = 100.0 if not failed_rules else 75.0

            validation_dto = ComplianceValidationDTO(
                validation_id=f"val_{framework}_{len(policies)}",
                is_compliant=len(failed_rules) == 0,
                compliance_score=compliance_score,
                framework=framework,
                failed_rules=failed_rules,
                passed_rules=passed_rules,
                remediation_required=[],
            )

            self.audit.log_success(
                "VALIDATE_COMPLIANCE",
                framework,
            )
            return Result[ComplianceValidationDTO](success=True, value=validation_dto)

        except AppError as e:
            error_msg = f"Compliance validation failed: {str(e)}"
            self.audit.log_failure("VALIDATE_COMPLIANCE", framework, [error_msg])
            return Result[ComplianceValidationDTO](success=False, errors=[error_msg])

    def get_compliance_rules(self, framework: str) -> List[ComplianceRuleDTO]:
        """Retrieve compliance rules for framework"""
        try:
            return self.policy_repo.find_compliance_rules(framework)
        except AppError as e:
            self.audit.log_failure("GET_COMPLIANCE_RULES", framework, [str(e)])
            return []

"""Auth/Network Security Validators - Domain-level business rule validation"""

from typing import List, Set
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
)


class AuthNetworkValidator:
    """
    Validates auth/network security domain rules.

    Single Responsibility: Enforce auth/network security business rules
    """

    # ============================================================================
    # NETWORK POLICY VALIDATION
    # ============================================================================

    def validate_network_policy(self, policy: NetworkPolicyDTO) -> List[str]:
        """
        Validate network security policy business rules.

        Rules:
        - Policy ID and name are required
        - Policy type must be valid
        - At least one rule (IP or VPC) must be specified
        """
        errors: List[str] = []

        if not policy.policy_id or not policy.policy_id.strip():
            errors.append("Policy ID is required and cannot be empty")

        if not policy.policy_name or not policy.policy_name.strip():
            errors.append("Policy name is required and cannot be empty")

        if policy.policy_type not in ["IP_WHITELIST", "VPC_RULES", "PERIMETER"]:
            errors.append(f"Invalid policy type: {policy.policy_type}")

        if (
            not policy.ip_whitelist_entries
            and not policy.vpc_rules
            and policy.policy_type != "PERIMETER"
        ):
            errors.append("At least one IP whitelist entry or VPC rule must be specified")

        return errors

    # ============================================================================
    # AUTHENTICATION POLICY VALIDATION
    # ============================================================================

    def validate_auth_policy(self, policy: AuthenticationPolicyDTO) -> List[str]:
        """
        Validate authentication policy business rules.

        Rules:
        - Policy ID and name are required
        - At least one auth method must be specified
        - MFA/SSO requirements must be consistent
        """
        errors: List[str] = []

        if not policy.policy_id or not policy.policy_id.strip():
            errors.append("Policy ID is required and cannot be empty")

        if not policy.policy_name or not policy.policy_name.strip():
            errors.append("Policy name is required and cannot be empty")

        if not policy.allowed_auth_methods:
            errors.append("At least one authentication method must be specified")

        # Validate that if MFA/SSO are required, corresponding methods are allowed
        if policy.requires_mfa and "MFA" not in policy.allowed_auth_methods:
            errors.append("MFA is required but MFA method is not in allowed methods")

        if policy.requires_sso and "SSO" not in policy.allowed_auth_methods:
            errors.append("SSO is required but SSO method is not in allowed methods")

        return errors

    # ============================================================================
    # COMPLIANCE RULE VALIDATION
    # ============================================================================

    def validate_compliance_rule(self, rule: ComplianceRuleDTO) -> List[str]:
        """
        Validate compliance rule business rules.

        Rules:
        - Rule ID and name are required
        - Framework must be valid
        - Severity level must be valid
        """
        errors: List[str] = []

        if not rule.rule_id or not rule.rule_id.strip():
            errors.append("Rule ID is required and cannot be empty")

        if not rule.rule_name or not rule.rule_name.strip():
            errors.append("Rule name is required and cannot be empty")

        valid_frameworks = ["SOC2", "HIPAA", "PCI_DSS", "GDPR", "INTERNAL"]
        if rule.framework not in valid_frameworks:
            errors.append(f"Invalid compliance framework: {rule.framework}")

        valid_severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        if rule.severity not in valid_severities:
            errors.append(f"Invalid severity level: {rule.severity}")

        return errors

    # ============================================================================
    # BATCH VALIDATION
    # ============================================================================

    def validate_policies_for_compliance(
        self, policies: List[NetworkPolicyDTO]
    ) -> List[str]:
        """
        Validate a set of network policies for compliance readiness.

        Rules:
        - All policies must be individually valid
        - Must have coverage across different policy types
        """
        errors: List[str] = []

        if not policies:
            errors.append("At least one policy must be defined for compliance")
            return errors

        policy_types: Set[str] = set()
        for policy in policies:
            policy_errors = self.validate_network_policy(policy)
            errors.extend(policy_errors)
            policy_types.add(policy.policy_type)

        # Check for policy type coverage
        if len(policy_types) < 2:
            errors.append("Compliance requires policies covering multiple types")

        return errors

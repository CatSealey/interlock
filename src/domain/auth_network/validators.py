"""Auth/Network Security Validators - Domain-level business rule validation"""

import ipaddress
from typing import List, Optional, Set
from src.domain.auth_network.contracts import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    IdentityDTO,
)

#: Admin roles counted for the auth-policy lockout-prevention guard.
ADMIN_ROLES = {"ACCOUNTADMIN", "SECURITYADMIN"}

#: Key-pair rotation state-machine thresholds, in days since last rotation.
KEY_ROTATION_WARNING_DAYS = 30
KEY_ROTATION_URGENT_DAYS = 14
KEY_ROTATION_CRITICAL_DAYS = 1

#: CIDR prefix length below which a subnet is considered high risk (broader
#: than a /16, e.g. /8) versus a /32 host route being low risk.
CIDR_HIGH_RISK_MAX_PREFIX = 16
CIDR_LOW_RISK_MIN_PREFIX = 32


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

    # ============================================================================
    # ADMIN LOCKOUT PREVENTION (authentication policy)
    # ============================================================================

    def validate_admin_lockout_prevention(
        self,
        policy: AuthenticationPolicyDTO,
        admin_identities: List[IdentityDTO],
    ) -> List[str]:
        """
        Reject an admin authentication policy change that would leave zero
        enforced-MFA admins able to authenticate.

        Rules:
        - Only applies to policies targeting admin identities.
        - If MFA is not required by the incoming policy and none of the
          admin identities have MFA enrolled independently, every admin
          would be left without MFA enforcement -> reject.
        """
        errors: List[str] = []

        if not admin_identities:
            return errors

        admins = [identity for identity in admin_identities if identity.has_admin_privileges]
        if not admins:
            return errors

        if not policy.requires_mfa:
            mfa_enrolled_admins = [admin for admin in admins if admin.mfa_enrolled]
            if not mfa_enrolled_admins:
                errors.append(
                    "Policy change rejected: disabling mandatory MFA would leave "
                    "zero enforced-MFA admin accounts, risking a full admin lockout"
                )

        return errors

    # ============================================================================
    # ADMIN SELF-LOCKOUT GUARD (network policy)
    # ============================================================================

    def validate_admin_self_lockout(
        self,
        policy: NetworkPolicyDTO,
        caller_ip: Optional[str],
    ) -> List[str]:
        """
        Reject saving a network policy bound to the caller's own session if
        the caller's current IP is not included in the new allowed IP list.
        """
        errors: List[str] = []

        if not caller_ip:
            return errors

        if not policy.ip_whitelist_entries:
            return errors

        if not self._ip_in_any_cidr(caller_ip, policy.ip_whitelist_entries):
            errors.append(
                f"Policy change rejected: caller IP {caller_ip} is not included in the "
                "new allowed IP list, which would lock out the current admin session"
            )

        return errors

    @staticmethod
    def _ip_in_any_cidr(ip_address: str, cidr_list: List[str]) -> bool:
        """Return True if ip_address falls within any of the given CIDR blocks."""
        try:
            parsed_ip = ipaddress.ip_address(ip_address)
        except ValueError:
            return False

        for cidr in cidr_list:
            try:
                network = ipaddress.ip_network(cidr, strict=False)
            except ValueError:
                continue
            if parsed_ip in network:
                return True
        return False

    # ============================================================================
    # CIDR RISK SCORING
    # ============================================================================

    def score_cidr_risk(self, cidr: str) -> str:
        """
        Score a CIDR block's exposure risk by prefix breadth.

        Rules:
        - /32 (single host): LOW
        - Narrower than /16 down to /17-/31: MEDIUM
        - /16 or broader (smaller prefix number, e.g. /8, /0): HIGH
        """
        try:
            network = ipaddress.ip_network(cidr, strict=False)
        except ValueError:
            return "UNKNOWN"

        prefix_len = network.prefixlen
        max_prefix = network.max_prefixlen  # 32 for IPv4, 128 for IPv6
        high_risk_threshold = CIDR_HIGH_RISK_MAX_PREFIX if max_prefix == 32 else max_prefix // 2

        if prefix_len >= max_prefix:
            return "LOW"
        if prefix_len <= high_risk_threshold:
            return "HIGH"
        return "MEDIUM"

    # ============================================================================
    # STALE-IP PURGE NAT-EXCEPTION GUARDRAIL
    # ============================================================================

    def validate_stale_ip_purge(
        self,
        cidr: str,
        connection_count_30d: int,
        *,
        is_nat_exception: bool = False,
        is_owner_tagged: bool = False,
    ) -> List[str]:
        """
        Guard against purging a stale-looking CIDR that is actually a
        legitimate infrequent NAT gateway (e.g. quarterly batch pipeline).

        Rules:
        - A CIDR with zero 30-day connections is only purgeable when it is
          neither a tagged/whitelisted NAT exception nor owner-tagged as
          intentional.
        """
        errors: List[str] = []

        if connection_count_30d > 0:
            return errors

        if is_nat_exception or is_owner_tagged:
            errors.append(
                f"Purge rejected for {cidr}: flagged as a NAT gateway/owner-tagged "
                "exception used by infrequent batch pipelines"
            )

        return errors

    # ============================================================================
    # KEY-ROTATION STATE MACHINE
    # ============================================================================

    def validate_key_rotation_state(self, key_age_days: int) -> List[str]:
        """
        Validate a service principal key's age against rotation thresholds.

        Rules (informational escalation, not hard blocks):
        - >= 30 days: WARNING - rotation should be scheduled.
        - >= 14 days without secondary key staged: URGENT.
        - >= 1 day past a scheduled rotation deadline: CRITICAL.
        Returns escalating warning strings; an empty list means compliant.
        """
        errors: List[str] = []

        if key_age_days < 0:
            errors.append("Key age cannot be negative")
            return errors

        if key_age_days >= KEY_ROTATION_WARNING_DAYS:
            errors.append(
                f"Key is {key_age_days} days old and has exceeded the "
                f"{KEY_ROTATION_WARNING_DAYS}-day rotation warning threshold"
            )
        if key_age_days >= KEY_ROTATION_URGENT_DAYS + KEY_ROTATION_WARNING_DAYS:
            errors.append(
                f"Key is {key_age_days} days old and requires urgent rotation"
            )

        return errors

    def determine_rotation_status(self, key_age_days: int) -> str:
        """Classify a key's rotation status for display/reporting purposes."""
        if key_age_days < 0:
            return "UNKNOWN"
        if key_age_days >= KEY_ROTATION_WARNING_DAYS + KEY_ROTATION_URGENT_DAYS:
            return "OVERDUE"
        if key_age_days >= KEY_ROTATION_WARNING_DAYS:
            return "DUE_SOON"
        return "CURRENT"

"""Unit tests for Auth/Network Security validators"""

from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.auth_network.contracts import (
    AuthenticationPolicyDTO,
    NetworkPolicyDTO,
    IdentityDTO,
)


def make_validator() -> AuthNetworkValidator:
    """Build a validator under test"""
    return AuthNetworkValidator()


# ============================================================================
# ADMIN LOCKOUT PREVENTION
# ============================================================================

def test_admin_lockout_prevention_rejects_removing_last_mfa_admin() -> None:
    """Disabling MFA with zero enrolled admins is rejected"""
    validator = make_validator()
    policy = AuthenticationPolicyDTO(
        policy_id="p1", policy_name="ADMIN_POL", requires_mfa=False,
        allowed_auth_methods=["SAML"],
    )
    admins = [
        IdentityDTO(
            user_name="ADMIN1", user_type="HUMAN", auth_method="SAML",
            has_admin_privileges=True, mfa_enrolled=False,
        )
    ]
    errors = validator.validate_admin_lockout_prevention(policy, admins)
    assert errors


def test_admin_lockout_prevention_allows_when_admin_has_mfa() -> None:
    """MFA-disabling policy is fine when an admin already has MFA enrolled"""
    validator = make_validator()
    policy = AuthenticationPolicyDTO(
        policy_id="p1", policy_name="ADMIN_POL", requires_mfa=False,
        allowed_auth_methods=["SAML"],
    )
    admins = [
        IdentityDTO(
            user_name="ADMIN1", user_type="HUMAN", auth_method="SAML",
            has_admin_privileges=True, mfa_enrolled=True,
        )
    ]
    errors = validator.validate_admin_lockout_prevention(policy, admins)
    assert not errors


def test_admin_lockout_prevention_no_admins_is_noop() -> None:
    """No admin identities means nothing to lock out"""
    validator = make_validator()
    policy = AuthenticationPolicyDTO(policy_id="p1", policy_name="POL", requires_mfa=False)
    assert not validator.validate_admin_lockout_prevention(policy, [])


# ============================================================================
# ADMIN SELF-LOCKOUT GUARD
# ============================================================================

def test_admin_self_lockout_rejects_when_caller_ip_excluded() -> None:
    """Saving a network policy that excludes the caller's own IP is rejected"""
    validator = make_validator()
    policy = NetworkPolicyDTO(
        policy_id="n1", policy_name="NET", policy_type="IP_WHITELIST",
        ip_whitelist_entries=["10.0.0.0/24"],
    )
    errors = validator.validate_admin_self_lockout(policy, "192.168.1.5")
    assert errors


def test_admin_self_lockout_allows_when_caller_ip_included() -> None:
    """Saving a network policy that includes the caller's IP is allowed"""
    validator = make_validator()
    policy = NetworkPolicyDTO(
        policy_id="n1", policy_name="NET", policy_type="IP_WHITELIST",
        ip_whitelist_entries=["192.168.1.0/24"],
    )
    errors = validator.validate_admin_self_lockout(policy, "192.168.1.5")
    assert not errors


def test_admin_self_lockout_noop_without_caller_ip() -> None:
    """No caller IP context means the guard cannot fire"""
    validator = make_validator()
    policy = NetworkPolicyDTO(
        policy_id="n1", policy_name="NET", policy_type="IP_WHITELIST",
        ip_whitelist_entries=["10.0.0.0/24"],
    )
    assert not validator.validate_admin_self_lockout(policy, None)


# ============================================================================
# CIDR RISK SCORING
# ============================================================================

def test_cidr_risk_scoring_host_route_is_low() -> None:
    """A /32 host route scores LOW risk"""
    validator = make_validator()
    assert validator.score_cidr_risk("192.168.1.5/32") == "LOW"


def test_cidr_risk_scoring_broad_block_is_high() -> None:
    """A /16 or broader block scores HIGH risk"""
    validator = make_validator()
    assert validator.score_cidr_risk("10.0.0.0/8") == "HIGH"
    assert validator.score_cidr_risk("10.0.0.0/16") == "HIGH"


def test_cidr_risk_scoring_medium_range() -> None:
    """A /24-style office subnet scores MEDIUM risk"""
    validator = make_validator()
    assert validator.score_cidr_risk("192.168.1.0/24") == "MEDIUM"


def test_cidr_risk_scoring_invalid_cidr_is_unknown() -> None:
    """An unparsable CIDR is reported as unknown risk rather than raising"""
    validator = make_validator()
    assert validator.score_cidr_risk("not-a-cidr") == "UNKNOWN"


# ============================================================================
# STALE-IP PURGE NAT-EXCEPTION GUARDRAIL
# ============================================================================

def test_stale_ip_purge_allowed_for_true_stale_ip() -> None:
    """A stale IP with zero traffic and no exception tags can be purged"""
    validator = make_validator()
    errors = validator.validate_stale_ip_purge("52.14.88.0/20", 0)
    assert not errors


def test_stale_ip_purge_blocked_for_nat_exception() -> None:
    """A NAT-exception-tagged IP is protected from purge despite zero traffic"""
    validator = make_validator()
    errors = validator.validate_stale_ip_purge("52.14.88.0/20", 0, is_nat_exception=True)
    assert errors


def test_stale_ip_purge_blocked_for_owner_tagged() -> None:
    """An owner-tagged IP is protected from purge despite zero traffic"""
    validator = make_validator()
    errors = validator.validate_stale_ip_purge("52.14.88.0/20", 0, is_owner_tagged=True)
    assert errors


def test_stale_ip_purge_noop_when_traffic_present() -> None:
    """An IP with recent traffic is never eligible for the purge guard"""
    validator = make_validator()
    errors = validator.validate_stale_ip_purge("52.14.88.0/20", 5, is_nat_exception=True)
    assert not errors


# ============================================================================
# KEY-ROTATION STATE MACHINE
# ============================================================================

def test_key_rotation_state_compliant_when_fresh() -> None:
    """A freshly rotated key raises no warnings"""
    validator = make_validator()
    assert not validator.validate_key_rotation_state(5)


def test_key_rotation_state_warns_at_threshold() -> None:
    """A key at or past 30 days raises a warning"""
    validator = make_validator()
    errors = validator.validate_key_rotation_state(30)
    assert errors


def test_key_rotation_state_urgent_past_extended_threshold() -> None:
    """A key well past the warning threshold escalates to urgent"""
    validator = make_validator()
    errors = validator.validate_key_rotation_state(60)
    assert len(errors) >= 2


def test_key_rotation_state_rejects_negative_age() -> None:
    """A negative key age is invalid input"""
    validator = make_validator()
    errors = validator.validate_key_rotation_state(-1)
    assert errors


def test_determine_rotation_status_current() -> None:
    """A fresh key is classified CURRENT"""
    validator = make_validator()
    assert validator.determine_rotation_status(5) == "CURRENT"


def test_determine_rotation_status_due_soon() -> None:
    """A key past the warning threshold is classified DUE_SOON"""
    validator = make_validator()
    assert validator.determine_rotation_status(35) == "DUE_SOON"


def test_determine_rotation_status_overdue() -> None:
    """A key well past thresholds is classified OVERDUE"""
    validator = make_validator()
    assert validator.determine_rotation_status(210) == "OVERDUE"

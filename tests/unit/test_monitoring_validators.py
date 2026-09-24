"""Unit tests for Monitoring domain validators."""

from datetime import datetime, timedelta, timezone

from src.domain.monitoring.validators import MonitoringValidator


# ============================================================================
# BRUTE FORCE
# ============================================================================

def test_is_brute_force_above_threshold() -> None:
    """More than 10 failed attempts in the window is flagged brute force."""
    assert MonitoringValidator.is_brute_force(11) is True


def test_is_brute_force_at_threshold_not_flagged() -> None:
    """Exactly 10 failed attempts is not (yet) brute force - strictly greater-than."""
    assert MonitoringValidator.is_brute_force(10) is False


def test_count_recent_failures_within_window() -> None:
    """Failures inside the 15-minute rolling window are counted."""
    now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    timestamps = [
        now - timedelta(minutes=1),
        now - timedelta(minutes=10),
        now - timedelta(minutes=20),  # outside window
    ]
    assert MonitoringValidator.count_recent_failures(timestamps, reference=now) == 2


# ============================================================================
# EXFILTRATION
# ============================================================================

def test_is_exfiltration_risk_flags_bulk_row_read() -> None:
    """Reading more than 100k rows is flagged as exfiltration risk."""
    assert MonitoringValidator.is_exfiltration_risk(100_001) is True


def test_is_exfiltration_risk_not_flagged_under_threshold() -> None:
    """Reading 100k or fewer rows with no unload command is not flagged."""
    assert MonitoringValidator.is_exfiltration_risk(100_000, "SELECT * FROM T") is False


def test_is_exfiltration_risk_flags_copy_into_stage() -> None:
    """A COPY INTO @stage statement is flagged regardless of row count."""
    assert MonitoringValidator.is_exfiltration_risk(10, "COPY INTO @stage FROM t") is True


def test_is_exfiltration_risk_flags_unload() -> None:
    """An UNLOAD statement is flagged regardless of row count."""
    assert MonitoringValidator.is_exfiltration_risk(1, "UNLOAD TO 's3://x'") is True


# ============================================================================
# TRUST CENTER SEVERITY TRIAGE
# ============================================================================

def test_triage_severity_orders_critical_first() -> None:
    """CRITICAL ranks before HIGH which ranks before MEDIUM."""
    assert MonitoringValidator.triage_severity("CRITICAL") < MonitoringValidator.triage_severity(
        "HIGH"
    )
    assert MonitoringValidator.triage_severity("HIGH") < MonitoringValidator.triage_severity(
        "MEDIUM"
    )


def test_sort_by_severity_orders_full_list() -> None:
    """A mixed severity list sorts from most to least severe."""
    ordered = MonitoringValidator.sort_by_severity(["LOW", "CRITICAL", "MEDIUM", "HIGH"])
    assert ordered == ["CRITICAL", "HIGH", "MEDIUM", "LOW"]


def test_triage_severity_unknown_value_sorts_last() -> None:
    """An unrecognized severity string sorts after every known severity."""
    assert MonitoringValidator.triage_severity("BOGUS") > MonitoringValidator.triage_severity(
        "LOW"
    )


# ============================================================================
# CREDIT CAP GUARDRAIL
# ============================================================================

def test_should_pause_for_credit_cap_pauses_noncritical_at_cap() -> None:
    """A non-critical category is paused once usage reaches the monthly cap."""
    assert MonitoringValidator.should_pause_for_credit_cap(100.0, 100, "ACCESS_HISTORY") is True


def test_should_pause_for_credit_cap_keeps_critical_active() -> None:
    """Login brute-force detection stays active even at 100% of the cap."""
    assert (
        MonitoringValidator.should_pause_for_credit_cap(150.0, 100, "LOGIN_BRUTE_FORCE") is False
    )


def test_should_pause_for_credit_cap_under_cap_not_paused() -> None:
    """A category under the cap is not paused."""
    assert MonitoringValidator.should_pause_for_credit_cap(50.0, 100, "ACCESS_HISTORY") is False


def test_should_pause_for_credit_cap_zero_cap_never_pauses() -> None:
    """A zero/unset credit cap disables the guardrail rather than pausing everything."""
    assert MonitoringValidator.should_pause_for_credit_cap(10.0, 0, "ACCESS_HISTORY") is False


# ============================================================================
# MAINTENANCE WINDOW SUPPRESSION
# ============================================================================

def test_is_within_maintenance_window_true_inside_range() -> None:
    """A detection timestamp inside the maintenance window is suppressed."""
    start = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, 4, 0, tzinfo=timezone.utc)
    detected = datetime(2026, 1, 1, 2, 0, tzinfo=timezone.utc)
    assert MonitoringValidator.is_within_maintenance_window(detected, start, end) is True


def test_is_within_maintenance_window_false_outside_range() -> None:
    """A detection timestamp outside the maintenance window is not suppressed."""
    start = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, 4, 0, tzinfo=timezone.utc)
    detected = datetime(2026, 1, 1, 5, 0, tzinfo=timezone.utc)
    assert MonitoringValidator.is_within_maintenance_window(detected, start, end) is False


def test_is_within_maintenance_window_false_when_unset() -> None:
    """No configured maintenance window means nothing is suppressed."""
    detected = datetime(2026, 1, 1, 5, 0, tzinfo=timezone.utc)
    assert MonitoringValidator.is_within_maintenance_window(detected, None, None) is False


# ============================================================================
# NOTIFICATION CHANNEL / CONFIG VALIDATION
# ============================================================================

def test_validate_notification_channel_accepts_valid_input() -> None:
    """A well-formed channel registration produces no errors."""
    errors = MonitoringValidator.validate_notification_channel(
        "https://hooks.slack.com/services/x", "HIGH", ["RBAC_DRIFT"]
    )
    assert not errors


def test_validate_notification_channel_rejects_bad_url() -> None:
    """A non-http(s) endpoint URL is rejected."""
    errors = MonitoringValidator.validate_notification_channel(
        "ftp://example.com", "HIGH", ["RBAC_DRIFT"]
    )
    assert any("endpoint_url" in e for e in errors)


def test_validate_notification_channel_rejects_empty_categories() -> None:
    """A channel with no subscribed categories is rejected."""
    errors = MonitoringValidator.validate_notification_channel(
        "https://example.com", "HIGH", []
    )
    assert any("subscribed_categories" in e for e in errors)


def test_validate_monitoring_config_rejects_nonpositive_values() -> None:
    """Non-positive credit cap or retention days are rejected."""
    errors = MonitoringValidator.validate_monitoring_config(0, -1)
    assert len(errors) == 2


def test_validate_monitoring_config_accepts_valid_values() -> None:
    """Valid credit cap and retention days produce no errors."""
    errors = MonitoringValidator.validate_monitoring_config(100, 365)
    assert not errors

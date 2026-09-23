"""Monitoring validators - shared business-rule guards.

Each guard is a pure function/staticmethod so services compose them without
duplicating threshold logic (DRY), mirroring
``src.domain.auth_network.validators``.
"""

from datetime import datetime, timezone
from typing import Iterable, List, Optional, Sequence

#: Temporary "show everything" default lookback window for monitoring reads,
#: used in place of a real 24-hour default until per-tab lookback UX lands.
#: 2 years covers the practical retention window of most ACCOUNT_USAGE views.
DEFAULT_LOOKBACK_HOURS_ALL = 24 * 365 * 2

#: Access History's event feed joins ACCESS_HISTORY to QUERY_HISTORY (for
#: ROWS_PRODUCED/QUERY_TEXT/ROLE_NAME, which ACCESS_HISTORY doesn't carry).
#: QUERY_HISTORY is large enough that a 2-year windowed join is impractically
#: slow for an interactive page load, so this feed gets its own, tighter
#: default instead of DEFAULT_LOOKBACK_HOURS_ALL.
DEFAULT_LOOKBACK_HOURS_ACCESS_HISTORY = 24 * 30

#: Login History 3.2: flag an IP with more than this many failed attempts
#: inside the rolling window below.
BRUTE_FORCE_FAILURE_THRESHOLD = 10
BRUTE_FORCE_WINDOW_MINUTES = 15

#: Access History 3.3: flag a single query reading more than this many rows
#: of sensitive/PII columns, or using an unload/export command.
EXFILTRATION_ROW_THRESHOLD = 100_000
EXFILTRATION_COMMAND_MARKERS = ("COPY INTO", "UNLOAD")

#: Task Monitoring 6.1: flag a serverless task whose credit consumption
#: exceeds this multiple of the account-wide per-task serverless baseline.
SERVERLESS_CREDIT_SPIKE_MULTIPLIER = 3.0

#: Trust Center severity triage ordering, high to low.
TRUST_SEVERITY_ORDER = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL")

#: Config 3.2 / edge case: pause non-critical heavy monitoring queries once
#: the monthly credit cap is fully consumed. Categories below are always
#: kept active regardless of cap exhaustion.
CRITICAL_MONITORING_CATEGORIES = frozenset({"LOGIN_BRUTE_FORCE", "RBAC_DRIFT_CRITICAL"})


class MonitoringValidator:
    """Business-rule guards for the Monitoring domain."""

    @staticmethod
    def is_brute_force(failed_attempts_in_window: int) -> bool:
        """RBAC/Login History 3.2: >10 failed attempts within the 15-minute window."""
        return failed_attempts_in_window > BRUTE_FORCE_FAILURE_THRESHOLD

    @staticmethod
    def count_recent_failures(
        failure_timestamps: Sequence[datetime], *, reference: Optional[datetime] = None
    ) -> int:
        """Count failures within the brute-force rolling window ending at ``reference``."""
        now = reference or datetime.now(timezone.utc)
        cutoff_seconds = BRUTE_FORCE_WINDOW_MINUTES * 60
        return sum(
            1
            for ts in failure_timestamps
            if 0 <= (now - ts).total_seconds() <= cutoff_seconds
        )

    @staticmethod
    def is_exfiltration_risk(
        rows_produced: int, query_text: Optional[str] = None
    ) -> bool:
        """Access History 3.3: bulk PII read (>100k rows) or COPY INTO/UNLOAD usage."""
        if rows_produced > EXFILTRATION_ROW_THRESHOLD:
            return True
        if not query_text:
            return False
        upper_text = query_text.upper()
        return any(marker in upper_text for marker in EXFILTRATION_COMMAND_MARKERS)

    @staticmethod
    def is_credit_spike(task_credits: float, baseline_credits: float) -> bool:
        """Task Monitoring 6.1: flag a serverless task exceeding the credit baseline."""
        if baseline_credits <= 0:
            return False
        return task_credits > baseline_credits * SERVERLESS_CREDIT_SPIKE_MULTIPLIER

    @staticmethod
    def triage_severity(severity: str) -> int:
        """Rank a Trust Center/CIS severity for sort order (0 = most severe)."""
        normalized = severity.upper()
        if normalized in TRUST_SEVERITY_ORDER:
            return TRUST_SEVERITY_ORDER.index(normalized)
        return len(TRUST_SEVERITY_ORDER)

    @staticmethod
    def sort_by_severity(severities: Iterable[str]) -> List[str]:
        """Sort a collection of severities from most to least critical."""
        return sorted(severities, key=MonitoringValidator.triage_severity)

    @staticmethod
    def should_pause_for_credit_cap(
        current_usage: float, monthly_credit_cap: float, category: str
    ) -> bool:
        """Config 3.2/edge case: pause a non-critical query once the credit cap is hit.

        Critical categories (login brute-force detection, critical RBAC
        drift) remain active even at 100% of the cap.
        """
        if category in CRITICAL_MONITORING_CATEGORIES:
            return False
        if monthly_credit_cap <= 0:
            return False
        return current_usage >= monthly_credit_cap

    @staticmethod
    def is_within_maintenance_window(
        detected_at: datetime,
        window_start: Optional[datetime],
        window_end: Optional[datetime],
    ) -> bool:
        """RBAC Drift 6.1 edge case: suppress drift alerts during a maintenance window."""
        if window_start is None or window_end is None:
            return False
        return window_start <= detected_at <= window_end

    @staticmethod
    def validate_notification_channel(
        endpoint_url: str, min_severity: str, subscribed_categories: Sequence[str]
    ) -> List[str]:
        """Validate a notification channel registration before persistence."""
        errors: List[str] = []
        if not endpoint_url or not endpoint_url.startswith(("http://", "https://")):
            errors.append("endpoint_url must be a valid http(s) URL")
        if min_severity.upper() not in TRUST_SEVERITY_ORDER:
            errors.append(f"min_severity must be one of {TRUST_SEVERITY_ORDER}")
        if not subscribed_categories:
            errors.append("subscribed_categories must not be empty")
        return errors

    @staticmethod
    def validate_monitoring_config(
        monthly_credit_cap: int, log_retention_days: int
    ) -> List[str]:
        """Validate monitoring configuration values before persistence."""
        errors: List[str] = []
        if monthly_credit_cap <= 0:
            errors.append("monthly_credit_cap must be a positive integer")
        if log_retention_days <= 0:
            errors.append("log_retention_days must be a positive integer")
        return errors

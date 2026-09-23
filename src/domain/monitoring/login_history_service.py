"""Login History Service - brute-force detection, IP blocking.

Reuses ``AuthNetworkExecutionGateway.get_login_history()`` (the same crawler
backing Auth/Network Security's ``AuditService``) rather than writing a
second ``LOGIN_HISTORY`` crawler, per LOGIN_HISTORY.md and the architecture
plan. Layers brute-force detection and 1-click IP blocking on top.
"""

from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import LoginAnomalyDTO, LoginAnomalyRepository
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.domain.monitoring.validators import MonitoringValidator
from src.domain.auth_network.execution_contracts import LoginHistoryDiscoveryGateway


class LoginHistoryService:
    """Service for authentication telemetry, brute-force detection, and IP blocking.

    Single Responsibility: classify LOGIN_HISTORY failures and flag/blocklist
    brute-force sources; delegates the underlying crawl to the shared
    Auth/Network gateway.
    """

    def __init__(
        self,
        anomaly_repository: LoginAnomalyRepository,
        auth_network_gateway: LoginHistoryDiscoveryGateway,
        monitoring_gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.anomaly_repo = anomaly_repository
        self.auth_network_gateway = auth_network_gateway
        self.monitoring_gateway = monitoring_gateway
        self.audit = audit_logger

    def get_anomalies(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> Result[Page[LoginAnomalyDTO]]:
        """Fetch login history, classify failures, and flag brute-force sources.

        ``page`` is applied in-memory, after brute-force counting: that
        classification needs every failed row across the whole window, so
        paging the raw fetch would under-count failures per IP.
        """
        try:
            rows = self.auth_network_gateway.get_login_history(hours=hours)
        except AppError as e:
            error_msg = f"Failed to fetch login history: {str(e)}"
            self.audit.log_failure("GET_LOGIN_ANOMALIES", "all", [error_msg])
            return Result[Page[LoginAnomalyDTO]](success=False, errors=[error_msg])

        failed_rows = [
            row for row in rows
            if str(row.get("IS_SUCCESS") or row.get("is_success") or "").upper() != "YES"
        ]
        failures_by_ip: Dict[str, List[datetime]] = defaultdict(list)
        for row in failed_rows:
            ip_address = str(row.get("CLIENT_IP") or row.get("client_ip") or "")
            timestamp = self._parse_timestamp(
                row.get("EVENT_TIMESTAMP") or row.get("event_timestamp")
            )
            if ip_address and timestamp is not None:
                failures_by_ip[ip_address].append(timestamp)

        anomalies = [self._build_anomaly(row, failures_by_ip) for row in failed_rows]
        # A login event that already happened never changes, so skip
        # re-writing rows that are already stored.
        self.anomaly_repo.save_many(anomalies, update_on_match=False)

        result_page = Page.of(anomalies, page)
        brute_force_count = sum(1 for a in result_page.items if a.brute_force_flag)
        self.audit.log_success(
            "GET_LOGIN_ANOMALIES", "all",
            {"anomaly_count": len(result_page.items), "brute_force_count": brute_force_count},
        )
        return Result[Page[LoginAnomalyDTO]](success=True, value=result_page)

    def _build_anomaly(
        self, row: Dict[str, Any], failures_by_ip: Dict[str, List[datetime]]
    ) -> LoginAnomalyDTO:
        """Build a LoginAnomalyDTO for one failed login row, flagging brute force."""
        ip_address = str(row.get("CLIENT_IP") or row.get("client_ip") or "")
        failure_count = MonitoringValidator.count_recent_failures(
            failures_by_ip.get(ip_address, [])
        )
        return LoginAnomalyDTO(
            user_name=str(row.get("USER_NAME") or row.get("user_name") or ""),
            client_ip=ip_address,
            auth_method=str(
                row.get("FIRST_AUTHENTICATION_FACTOR")
                or row.get("first_authentication_factor") or "PASSWORD"
            ),
            error_code=self._stringify(row.get("ERROR_CODE") or row.get("error_code")),
            error_message=row.get("ERROR_MESSAGE") or row.get("error_message"),
            timestamp=str(row.get("EVENT_TIMESTAMP") or row.get("event_timestamp") or ""),
            brute_force_flag=MonitoringValidator.is_brute_force(failure_count),
        )

    @staticmethod
    def _stringify(value: Any) -> Optional[str]:
        """Coerce a raw Snowflake value (e.g. a NUMBER error code) to str, or None."""
        return None if value is None else str(value)

    @staticmethod
    def _parse_timestamp(value: Any) -> Any:
        """Best-effort parse of a LOGIN_HISTORY timestamp into a timezone-aware datetime."""
        if isinstance(value, datetime):
            return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
            except ValueError:
                return None
        return None

    def block_ip(self, ip_address: str) -> Result[bool]:
        """1-click block: add the IP to the account's network policy blocklist."""
        try:
            succeeded = bool(self.monitoring_gateway.block_ip_address(ip_address))
        except AppError as e:
            error_msg = f"Failed to block IP {ip_address}: {str(e)}"
            self.audit.log_failure("BLOCK_IP", ip_address, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not succeeded:
            error_msg = f"Block IP action returned failure for {ip_address}"
            self.audit.log_failure("BLOCK_IP", ip_address, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success("BLOCK_IP", ip_address)
        return Result[bool](success=True, value=True)

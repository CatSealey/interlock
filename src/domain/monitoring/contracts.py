"""Monitoring domain contracts - DTOs and repository Protocols.

Mirrors the Auth/Network Security domain's ``contracts.py``: frozen-dataclass
DTOs whose fields match each tab's documented REST schema
(``Documentation/Features/tabs/Monitoring/*.md``), plus one repository
Protocol per capability.
"""
# pylint: disable=too-many-instance-attributes
# These DTOs intentionally mirror each tab's documented REST schema field for
# field; splitting any of them would drift from that schema, not improve
# cohesion.

from typing import Any, Dict, List, Optional, Protocol
from dataclasses import dataclass, field


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass(frozen=True)
class DriftFindingDTO:
    """DTO for an RBAC drift finding (RBAC_DRIFT.md REST schema)."""
    finding_id: str
    entity_type: str
    entity_name: str
    drift_type: str
    detected_grant: str
    risk_severity: str
    remediation_ddl: str
    detected_at: Optional[str] = None
    status: str = "OPEN"


@dataclass(frozen=True)
class TaskExecutionDTO:
    """DTO for a task execution record (TASK_MONITORING.md REST schema)."""
    task_name: str
    state: str
    error_code: Optional[str]
    error_message: Optional[str]
    duration_seconds: int
    child_tasks_affected: List[str] = field(default_factory=list)
    credit_spike_flag: bool = False
    database_name: str = ""
    schema_name: str = ""


@dataclass(frozen=True)
class AlertExecutionDTO:
    """DTO for an alert execution record (ALERT_MONITORING.md REST schema)."""
    alert_name: str
    schedule: str
    condition_result: str
    action_result: str
    error_message: Optional[str]
    last_evaluation_timestamp: str
    database_name: str = ""
    schema_name: str = ""


@dataclass(frozen=True)
class PipeStatusDTO:
    """DTO for a Snowpipe status record (DATA_INGESTION.md REST schema)."""
    pipe_name: str
    status: str
    failed_file: Optional[str]
    error_message: Optional[str]
    error_count_24h: int
    database_name: str = ""
    schema_name: str = ""


@dataclass(frozen=True)
class TrustFindingDTO:
    """DTO for a Trust Center finding (TRUST_CENTER.md REST schema)."""
    finding_id: str
    scanner_package: str
    rule_id: str
    description: str
    severity: str
    status: str
    remediation_ddl: Optional[str] = None
    exception_reason: Optional[str] = None
    exception_expires_at: Optional[str] = None


@dataclass(frozen=True)
class AccessEventDTO:
    """DTO for a column-level access event (ACCESS_HISTORY.md REST schema)."""
    query_id: str
    user_name: str
    executing_role: str
    view_accessed: Optional[str]
    base_table_accessed: Optional[str]
    base_columns_read: List[str] = field(default_factory=list)
    rows_produced: int = 0
    query_text: Optional[str] = None
    exfiltration_flag: bool = False


@dataclass(frozen=True)
class LoginAnomalyDTO:
    """DTO for a login anomaly record (LOGIN_HISTORY.md REST schema)."""
    user_name: str
    client_ip: str
    auth_method: str
    error_code: Optional[str]
    error_message: Optional[str]
    timestamp: str
    brute_force_flag: bool = False


@dataclass(frozen=True)
class NotificationChannelDTO:
    """DTO for a notification channel (NOTIFICATIONS.md REST schema)."""
    channel_id: str
    type: str
    endpoint_url: str
    min_severity: str
    subscribed_categories: List[str] = field(default_factory=list)
    status: str = "ACTIVE"


@dataclass(frozen=True)
class DeliveryAttemptDTO:
    """DTO for a notification delivery attempt (webhook retry/DLQ log)."""
    attempt_id: str
    channel_id: str
    payload: str
    attempt_number: int
    status: str
    attempted_at: str
    response_code: Optional[int] = None
    error_message: Optional[str] = None
    next_retry_at: Optional[str] = None


@dataclass(frozen=True)
class MonitoringConfigDTO:
    """DTO for global monitoring configuration (CONFIG.md REST schema)."""
    assigned_warehouse: str
    monthly_credit_cap: int
    schedules: Dict[str, str] = field(default_factory=dict)
    log_retention_days: int = 365
    current_credit_usage: float = 0.0


@dataclass(frozen=True)
class DashboardSummaryDTO:
    """DTO for the consolidated executive observability dashboard."""
    overall_health_pct: float
    rbac_drift_open_findings: int
    task_success_count: int
    task_failure_count: int
    ingestion_running_count: int
    ingestion_error_count: int
    login_success_rate_pct: float
    trust_center_score: int
    active_notification_channels: int
    monthly_credit_cap: int
    current_credit_usage: float


# ============================================================================
# REPOSITORY PROTOCOLS (contracts)
# ============================================================================

class RbacDriftRepository(Protocol):
    """Repository protocol for persisted RBAC drift findings."""

    def save(self, entity: DriftFindingDTO) -> DriftFindingDTO:
        """Persist a drift finding."""
        ...

    def save_many(
        self, entities: List[DriftFindingDTO], update_on_match: bool = True
    ) -> List[DriftFindingDTO]:
        """Persist many drift findings in a single round-trip."""
        ...

    def find_all(self) -> List[DriftFindingDTO]:
        """Retrieve all drift findings."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[DriftFindingDTO]:
        """Retrieve a drift finding by ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a drift finding by ID."""
        ...


class TaskRepository(Protocol):
    """Repository protocol for cached task execution snapshots."""

    def save(self, entity: TaskExecutionDTO) -> TaskExecutionDTO:
        """Persist a task execution snapshot."""
        ...

    def save_many(
        self, entities: List[TaskExecutionDTO], update_on_match: bool = True
    ) -> List[TaskExecutionDTO]:
        """Persist many task execution snapshots in a single round-trip."""
        ...

    def find_all(self) -> List[TaskExecutionDTO]:
        """Retrieve all cached task execution snapshots."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[TaskExecutionDTO]:
        """Retrieve a task execution snapshot by task name."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a task execution snapshot by task name."""
        ...


class AlertRepository(Protocol):
    """Repository protocol for cached alert execution snapshots."""

    def save(self, entity: AlertExecutionDTO) -> AlertExecutionDTO:
        """Persist an alert execution snapshot."""
        ...

    def save_many(
        self, entities: List[AlertExecutionDTO], update_on_match: bool = True
    ) -> List[AlertExecutionDTO]:
        """Persist many alert execution snapshots in a single round-trip."""
        ...

    def find_all(self) -> List[AlertExecutionDTO]:
        """Retrieve all cached alert execution snapshots."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[AlertExecutionDTO]:
        """Retrieve an alert execution snapshot by alert name."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete an alert execution snapshot by alert name."""
        ...


class IngestionRepository(Protocol):
    """Repository protocol for cached pipe status snapshots."""

    def save(self, entity: PipeStatusDTO) -> PipeStatusDTO:
        """Persist a pipe status snapshot."""
        ...

    def save_many(
        self, entities: List[PipeStatusDTO], update_on_match: bool = True
    ) -> List[PipeStatusDTO]:
        """Persist many pipe status snapshots in a single round-trip."""
        ...

    def find_all(self) -> List[PipeStatusDTO]:
        """Retrieve all cached pipe status snapshots."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[PipeStatusDTO]:
        """Retrieve a pipe status snapshot by pipe name."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a pipe status snapshot by pipe name."""
        ...


class TrustCenterRepository(Protocol):
    """Repository protocol for Trust Center findings."""

    def save(self, entity: TrustFindingDTO) -> TrustFindingDTO:
        """Persist a Trust Center finding."""
        ...

    def save_many(
        self, entities: List[TrustFindingDTO], update_on_match: bool = True
    ) -> List[TrustFindingDTO]:
        """Persist many Trust Center findings in a single round-trip."""
        ...

    def find_all(self) -> List[TrustFindingDTO]:
        """Retrieve all Trust Center findings."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[TrustFindingDTO]:
        """Retrieve a Trust Center finding by ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a Trust Center finding by ID."""
        ...


class AccessHistoryRepository(Protocol):
    """Repository protocol for cached access history events."""

    def save(self, entity: AccessEventDTO) -> AccessEventDTO:
        """Persist an access history event."""
        ...

    def save_many(
        self, entities: List[AccessEventDTO], update_on_match: bool = True
    ) -> List[AccessEventDTO]:
        """Persist many access history events in a single round-trip."""
        ...

    def find_all(self) -> List[AccessEventDTO]:
        """Retrieve all cached access history events."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[AccessEventDTO]:
        """Retrieve an access history event by query ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete an access history event by query ID."""
        ...


class LoginAnomalyRepository(Protocol):
    """Repository protocol for detected login anomalies."""

    def save(self, entity: LoginAnomalyDTO) -> LoginAnomalyDTO:
        """Persist a login anomaly."""
        ...

    def save_many(
        self, entities: List[LoginAnomalyDTO], update_on_match: bool = True
    ) -> List[LoginAnomalyDTO]:
        """Persist many login anomalies in a single round-trip."""
        ...

    def find_all(self) -> List[LoginAnomalyDTO]:
        """Retrieve all login anomalies."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[LoginAnomalyDTO]:
        """Retrieve a login anomaly by composite ID (client_ip)."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a login anomaly by ID."""
        ...


class NotificationChannelRepository(Protocol):
    """Repository protocol for notification channels and delivery attempts."""

    def save(self, entity: NotificationChannelDTO) -> NotificationChannelDTO:
        """Persist a notification channel."""
        ...

    def find_all(self) -> List[NotificationChannelDTO]:
        """Retrieve all notification channels."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[NotificationChannelDTO]:
        """Retrieve a notification channel by ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a notification channel by ID."""
        ...

    def save_delivery_attempt(self, entity: DeliveryAttemptDTO) -> DeliveryAttemptDTO:
        """Persist a delivery attempt (retry/DLQ log entry)."""
        ...

    def find_delivery_attempts(self, channel_id: str) -> List[DeliveryAttemptDTO]:
        """Retrieve delivery attempts for a channel."""
        ...


class MonitoringConfigRepository(Protocol):
    """Repository protocol for the singleton monitoring configuration document."""

    def save(self, entity: MonitoringConfigDTO) -> MonitoringConfigDTO:
        """Persist the monitoring configuration."""
        ...

    def find_all(self) -> List[MonitoringConfigDTO]:
        """Retrieve all persisted configuration snapshots (should be at most one)."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[MonitoringConfigDTO]:
        """Retrieve the monitoring configuration by its singleton ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete the monitoring configuration."""
        ...


# ============================================================================
# MISC SHARED TYPES
# ============================================================================

#: Row shape returned by execution-gateway discovery queries - a single
#: Snowflake ``ACCOUNT_USAGE``/``SHOW`` result row as a plain dict.
GatewayRow = Dict[str, Any]

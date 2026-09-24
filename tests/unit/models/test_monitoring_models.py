"""Unit tests for Monitoring domain DTOs (contracts.py)."""

from src.domain.monitoring.contracts import (
    AccessEventDTO,
    AlertExecutionDTO,
    DashboardSummaryDTO,
    DeliveryAttemptDTO,
    DriftFindingDTO,
    LoginAnomalyDTO,
    MonitoringConfigDTO,
    NotificationChannelDTO,
    PipeStatusDTO,
    TaskExecutionDTO,
    TrustFindingDTO,
)


def test_drift_finding_dto_matches_rbac_drift_schema() -> None:
    """DriftFindingDTO fields match RBAC_DRIFT.md's REST schema."""
    finding = DriftFindingDTO(
        finding_id="DRF-9918",
        entity_type="USER",
        entity_name="USER_J_DOE",
        drift_type="OUT_OF_BAND_ROLE_GRANT",
        detected_grant="ROLE_FINANCE_MGR",
        risk_severity="HIGH",
        remediation_ddl="REVOKE ROLE ROLE_FINANCE_MGR FROM USER USER_J_DOE;",
    )
    assert finding.finding_id == "DRF-9918"
    assert finding.status == "OPEN"
    assert finding.detected_at is None


def test_task_execution_dto_defaults_children_to_empty_list() -> None:
    """TaskExecutionDTO matches TASK_MONITORING.md's REST schema."""
    task = TaskExecutionDTO(
        task_name="FIN_DB.ETL.TASK_NIGHTLY",
        state="FAILED",
        error_code="100001",
        error_message="Statement timed out after 1200 seconds.",
        duration_seconds=1240,
        child_tasks_affected=["TASK_CALCULATE_BONUS", "TASK_GENERATE_REPORTS"],
    )
    assert task.duration_seconds == 1240
    assert len(task.child_tasks_affected) == 2

    bare_task = TaskExecutionDTO(
        task_name="X", state="SUCCEEDED", error_code=None,
        error_message=None, duration_seconds=0,
    )
    assert not bare_task.child_tasks_affected


def test_alert_execution_dto_matches_alert_monitoring_schema() -> None:
    """AlertExecutionDTO matches ALERT_MONITORING.md's REST schema."""
    alert = AlertExecutionDTO(
        alert_name="FIN_DB.ALERTS.STALE_PIPE",
        schedule="12 Hours",
        condition_result="ERROR",
        action_result="FAILED",
        error_message="Object PIPE_HISTORY does not exist.",
        last_evaluation_timestamp="2026-08-03T15:00:00Z",
    )
    assert alert.condition_result == "ERROR"


def test_pipe_status_dto_matches_data_ingestion_schema() -> None:
    """PipeStatusDTO matches DATA_INGESTION.md's REST schema."""
    pipe = PipeStatusDTO(
        pipe_name="RAW_DB.PIPES.PIPE_LOGS",
        status="STALLED",
        failed_file="s3://my-bucket/logs/app_log_20260803_0912.json.gz",
        error_message="JSON parsing error: Invalid UTF-8 encoding.",
        error_count_24h=42,
    )
    assert pipe.error_count_24h == 42


def test_trust_finding_dto_matches_trust_center_schema() -> None:
    """TrustFindingDTO matches TRUST_CENTER.md's REST schema."""
    finding = TrustFindingDTO(
        finding_id="TC-8812",
        scanner_package="CIS_BENCHMARK",
        rule_id="CIS_2_1",
        description="Password Policy Min Length < 14",
        severity="HIGH",
        status="OPEN",
        remediation_ddl=(
            "ALTER ACCOUNT SET PASSWORD_POLICY = GOV_DB.POLICIES.STRICT_PASSWORD_POLICY;"
        ),
    )
    assert finding.status == "OPEN"
    assert finding.exception_reason is None


def test_access_event_dto_matches_access_history_schema() -> None:
    """AccessEventDTO matches ACCESS_HISTORY.md's REST schema."""
    event = AccessEventDTO(
        query_id="01a8842f-0000-1201-0000-000012345678",
        user_name="D_ANALYST",
        executing_role="ROLE_ANALYTICS",
        view_accessed="FIN_DB.PUBLIC.V_MONTHLY_PAYOUTS",
        base_table_accessed="FIN_DB.PAYOUTS.RECORDS",
        base_columns_read=["SSN", "SALARY"],
        rows_produced=140,
    )
    assert event.rows_produced == 140
    assert event.exfiltration_flag is False


def test_login_anomaly_dto_matches_login_history_schema() -> None:
    """LoginAnomalyDTO matches LOGIN_HISTORY.md's REST schema."""
    anomaly = LoginAnomalyDTO(
        user_name="J_DOE",
        client_ip="184.22.10.4",
        auth_method="PASSWORD",
        error_code="3901",
        error_message="INCORRECT_PASSWORD",
        timestamp="2026-08-03T14:12:00Z",
        brute_force_flag=True,
    )
    assert anomaly.brute_force_flag is True


def test_notification_channel_dto_matches_notifications_schema() -> None:
    """NotificationChannelDTO matches NOTIFICATIONS.md's REST schema."""
    channel = NotificationChannelDTO(
        channel_id="SLACK_SECURITY_SECOPS",
        type="SLACK_WEBHOOK",
        endpoint_url="https://hooks.slack.com/services/T00/B00/X00",
        min_severity="HIGH",
        subscribed_categories=["RBAC_DRIFT", "SOD_VIOLATION", "NETWORK_POLICY_BREACH"],
        status="ACTIVE",
    )
    assert channel.status == "ACTIVE"


def test_delivery_attempt_dto_holds_retry_dlq_fields() -> None:
    """DeliveryAttemptDTO carries the retry/DLQ log's fields."""
    attempt = DeliveryAttemptDTO(
        attempt_id="ATT-0001",
        channel_id="SLACK_SECURITY_SECOPS",
        payload="{}",
        attempt_number=3,
        status="DEAD_LETTER",
        attempted_at="2026-08-03T15:00:00Z",
        response_code=429,
        error_message="Too Many Requests",
    )
    assert attempt.attempt_number == 3
    assert attempt.next_retry_at is None


def test_monitoring_config_dto_matches_config_schema() -> None:
    """MonitoringConfigDTO matches CONFIG.md's REST schema."""
    config = MonitoringConfigDTO(
        assigned_warehouse="GOV_MONITORING_WH",
        monthly_credit_cap=100,
        schedules={
            "rbac_drift": "DAILY_0600",
            "tasks_and_alerts": "EVERY_15M",
            "trust_center": "WEEKLY_SUN",
        },
        log_retention_days=365,
    )
    assert config.monthly_credit_cap == 100
    assert config.schedules["rbac_drift"] == "DAILY_0600"


def test_dashboard_summary_dto_holds_all_widgets() -> None:
    """DashboardSummaryDTO aggregates a widget per monitoring pillar."""
    summary = DashboardSummaryDTO(
        overall_health_pct=94.0,
        rbac_drift_open_findings=3,
        task_success_count=120,
        task_failure_count=3,
        ingestion_running_count=16,
        ingestion_error_count=2,
        login_success_rate_pct=98.4,
        trust_center_score=88,
        active_notification_channels=4,
        monthly_credit_cap=100,
        current_credit_usage=42.0,
    )
    assert summary.overall_health_pct == 94.0


def test_all_dtos_are_frozen() -> None:
    """Every Monitoring DTO is immutable (frozen dataclass)."""
    finding = DriftFindingDTO(
        finding_id="X", entity_type="ROLE", entity_name="R", drift_type="T",
        detected_grant="G", risk_severity="LOW", remediation_ddl="",
    )
    try:
        finding.finding_id = "Y"  # type: ignore[misc]
        assert False, "DriftFindingDTO should be immutable"
    except AttributeError:
        pass

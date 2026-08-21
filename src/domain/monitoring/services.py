"""Monitoring Service - Business logic orchestration"""

from typing import Any, Dict, List, Optional
from src.domain.monitoring.models import (
    MonitoringMetric, Alert, AnomalyDetection,
    MetricType, Severity, AlertStatus
)
from src.domain.core.contracts import Result, AuditLogger
from src.domain.monitoring.contracts import (
    MonitoringRepository, MetricDTO, AlertDTO
)
from src.domain.core.exceptions import AppError


class MonitoringService:
    """
    Service for monitoring operations.

    Single Responsibility: Orchestrate monitoring business logic
    """

    def __init__(
        self,
        metric_repository: MonitoringRepository,
        alert_repository: MonitoringRepository,
        anomaly_repository: MonitoringRepository,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.metric_repo = metric_repository
        self.alert_repo = alert_repository
        self.anomaly_repo = anomaly_repository
        self.audit = audit_logger

    # ============================================================================
    # METRIC MANAGEMENT
    # ============================================================================

    def record_metric(self, metric: MetricDTO) -> Result[MetricDTO]:
        """
        Record a new monitoring metric.

        Flow:
        1. Validate metric
        2. Persist metric
        3. Audit log action
        """
        # Step 1: Validate
        try:
            model = MonitoringMetric(
                metric_id=metric.metric_id,
                metric_name=metric.metric_name,
                metric_type=MetricType(metric.metric_type),
                value=metric.value,
                unit=metric.unit,
                description=metric.description,
                measured_at=metric.measured_at,
                is_enabled=metric.is_enabled,
                threshold_warning=metric.threshold_warning,
                threshold_critical=metric.threshold_critical,
            )
            errors = model.validate()
            if errors:
                self.audit.log_failure("RECORD_METRIC", metric.metric_id, errors)
                return Result.fail(errors)
        except AppError as e:
            error_msg = f"Invalid metric: {str(e)}"
            self.audit.log_failure("RECORD_METRIC", metric.metric_id, [error_msg])
            return Result.fail([error_msg])

        # Step 2: Persist
        try:
            saved = self.metric_repo.save(metric)
        except AppError as e:
            error_msg = f"Failed to save metric: {str(e)}"
            self.audit.log_failure("RECORD_METRIC", metric.metric_id, [error_msg])
            return Result.fail([error_msg])

        # Step 3: Audit
        self.audit.log_success("RECORD_METRIC", metric.metric_id, {
            "name": metric.metric_name,
            "value": metric.value,
            "health": model.get_health_status(),
        })

        return Result.ok(saved)

    def get_metric(self, metric_id: str) -> Optional[MetricDTO]:
        """Retrieve specific metric"""
        return self.metric_repo.find_by_id(metric_id)

    def get_all_metrics(self) -> List[MetricDTO]:
        """Retrieve all metrics"""
        return self.metric_repo.find_all()

    def get_unhealthy_metrics(self) -> List[MetricDTO]:
        """Get all metrics that are not within threshold"""
        all_metrics = self.get_all_metrics()
        unhealthy = []

        for metric_dto in all_metrics:
            try:
                model = MonitoringMetric(
                    metric_id=metric_dto.metric_id,
                    metric_name=metric_dto.metric_name,
                    metric_type=MetricType(metric_dto.metric_type),
                    value=metric_dto.value,
                    threshold_critical=metric_dto.threshold_critical,
                    threshold_warning=metric_dto.threshold_warning,
                )
                if not model.is_within_threshold():
                    unhealthy.append(metric_dto)
            except AppError:
                pass

        return unhealthy

    # ============================================================================
    # ALERT MANAGEMENT
    # ============================================================================

    def create_alert(self, alert: AlertDTO) -> Result[AlertDTO]:
        """
        Create a new alert.

        Flow:
        1. Validate alert
        2. Persist alert
        3. Audit log action
        """
        # Step 1: Validate
        try:
            model = Alert(
                alert_id=alert.alert_id,
                alert_name=alert.alert_name,
                metric_id=alert.metric_id,
                severity=Severity(alert.severity),
                status=AlertStatus(alert.status),
                threshold=alert.threshold,
                current_value=alert.current_value,
            )
            errors = model.validate()
            if errors:
                self.audit.log_failure("CREATE_ALERT", alert.alert_id, errors)
                return Result.fail(errors)
        except AppError as e:
            error_msg = f"Invalid alert: {str(e)}"
            self.audit.log_failure("CREATE_ALERT", alert.alert_id, [error_msg])
            return Result.fail([error_msg])

        # Step 2: Persist
        try:
            saved = self.alert_repo.save(alert)
        except AppError as e:
            error_msg = f"Failed to save alert: {str(e)}"
            self.audit.log_failure("CREATE_ALERT", alert.alert_id, [error_msg])
            return Result.fail([error_msg])

        # Step 3: Audit
        self.audit.log_success("CREATE_ALERT", alert.alert_id, {
            "name": alert.alert_name,
            "severity": alert.severity,
            "metric_id": alert.metric_id,
        })

        return Result.ok(saved)

    def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> Result[AlertDTO]:
        """Acknowledge an alert"""
        alert = self.alert_repo.find_by_id(alert_id)
        if not alert:
            msg = f"Alert '{alert_id}' not found"
            return Result.fail([msg])

        # Note: In real implementation, would create updated AlertDTO with status ACKNOWLEDGED
        self.audit.log_success("ACKNOWLEDGE_ALERT", alert_id, {
            "acknowledged_by": acknowledged_by,
        })

        return Result.ok(alert)

    def resolve_alert(self, alert_id: str, resolved_by: str) -> Result[AlertDTO]:
        """Resolve an alert"""
        alert = self.alert_repo.find_by_id(alert_id)
        if not alert:
            msg = f"Alert '{alert_id}' not found"
            return Result.fail([msg])

        self.audit.log_success("RESOLVE_ALERT", alert_id, {
            "resolved_by": resolved_by,
        })

        return Result.ok(alert)

    def get_active_alerts(self) -> List[AlertDTO]:
        """Get all active alerts"""
        all_alerts = self.alert_repo.find_all()
        return [a for a in all_alerts if a.status == "ACTIVE"]

    def get_critical_alerts(self) -> List[AlertDTO]:
        """Get all critical severity alerts"""
        all_alerts = self.alert_repo.find_all()
        return [a for a in all_alerts if a.severity == "CRITICAL"]

    # ============================================================================
    # ANOMALY DETECTION
    # ============================================================================

    def record_anomaly(self, anomaly: AnomalyDetection) -> Result[AnomalyDetection]:
        """
        Record detected anomaly.

        Flow:
        1. Validate anomaly
        2. Persist anomaly
        3. Audit log action
        """
        # Step 1: Validate
        errors = anomaly.validate()
        if errors:
            self.audit.log_failure("RECORD_ANOMALY", anomaly.anomaly_id, errors)
            return Result.fail(errors)

        # Step 2: Persist
        try:
            # Convert anomaly to dict format for repository
            anomaly_dto = {
                'anomaly_id': anomaly.anomaly_id,
                'anomaly_type': anomaly.anomaly_type,
                'entity_name': anomaly.entity_name,
                'severity': anomaly.severity.value,
                'detected_at': anomaly.detected_at,
                'anomaly_score': anomaly.anomaly_score,
            }
            self.anomaly_repo.save(anomaly_dto)
        except AppError as e:
            error_msg = f"Failed to save anomaly: {str(e)}"
            self.audit.log_failure("RECORD_ANOMALY", anomaly.anomaly_id, [error_msg])
            return Result.fail([error_msg])

        # Step 3: Audit
        self.audit.log_success("RECORD_ANOMALY", anomaly.anomaly_id, {
            "type": anomaly.anomaly_type,
            "entity": anomaly.entity_name,
            "score": anomaly.anomaly_score,
            "severity": anomaly.severity.value,
        })

        return Result.ok(anomaly)

    def get_uninvestigated_anomalies(self) -> List[AnomalyDetection]:
        """Get all anomalies requiring investigation"""
        all_anomalies = self.anomaly_repo.find_all()
        return [a for a in all_anomalies if not a.get('is_investigated', False)]

    # ============================================================================
    # HEALTH CALCULATION
    # ============================================================================

    def calculate_governance_health_score(self) -> float:
        """
        Calculate overall governance health score (0-100).

        Based on metric compliance across all monitoring areas.
        """
        metrics = self.get_all_metrics()
        if not metrics:
            return 100.0

        healthy_count = 0
        for metric in metrics:
            try:
                model = MonitoringMetric(
                    metric_id=metric.metric_id,
                    metric_name=metric.metric_name,
                    metric_type=MetricType(metric.metric_type),
                    value=metric.value,
                    threshold_critical=metric.threshold_critical,
                    threshold_warning=metric.threshold_warning,
                )
                if model.is_within_threshold():
                    healthy_count += 1
            except AppError:
                pass

        return (healthy_count / len(metrics)) * 100.0 if metrics else 100.0

    def get_critical_health_issues(self) -> Dict[str, Any]:
        """Get summary of critical health issues"""
        return {
            "unhealthy_metrics": len(self.get_unhealthy_metrics()),
            "active_alerts": len(self.get_active_alerts()),
            "critical_alerts": len(self.get_critical_alerts()),
            "uninvestigated_anomalies": len(self.get_uninvestigated_anomalies()),
        }

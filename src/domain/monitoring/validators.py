"""Monitoring Validators - Encapsulate validation logic"""

from typing import Any, List
from src.domain.monitoring.models import (
    MonitoringMetric, Alert, AnomalyDetection, MetricType, Severity, AlertStatus
)
from src.domain.contracts.monitoring import MonitoringValidator, MetricDTO, AlertDTO


class MetricValidator(MonitoringValidator):
    """Monitoring metric validation logic"""

    def validate_metric(self, metric: MetricDTO) -> List[str]:
        """Validate metric DTO"""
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
        return model.validate()

    def validate_metric_value(self, metric_type: str, value: float) -> List[str]:
        """Validate metric value for specific type"""
        errors = []

        try:
            m_type = MetricType(metric_type)

            # Percentage metrics must be 0-100
            if m_type in [MetricType.COMPLIANCE_PERCENTAGE, MetricType.POLICY_ADHERENCE]:
                if value < 0 or value > 100:
                    errors.append(f"{metric_type} must be between 0 and 100")

            # Query execution time must be positive
            if m_type == MetricType.QUERY_EXECUTION and value < 0:
                errors.append("Query execution time cannot be negative")

        except ValueError:
            errors.append(f"Invalid metric type: {metric_type}")

        return errors

    def is_valid_threshold(self, threshold: float, metric_type: str) -> bool:
        """Check if threshold is valid for metric type"""
        try:
            m_type = MetricType(metric_type)

            # Percentage thresholds must be 0-100
            if m_type in [MetricType.COMPLIANCE_PERCENTAGE, MetricType.POLICY_ADHERENCE]:
                return 0 <= threshold <= 100

            return threshold >= 0

        except ValueError:
            return False


class AlertValidator:
    """Alert validation logic"""

    def validate_alert(self, alert: AlertDTO) -> List[str]:
        """Validate alert DTO"""
        model = Alert(
            alert_id=alert.alert_id,
            alert_name=alert.alert_name,
            metric_id=alert.metric_id,
            severity=Severity(alert.severity),
            status=AlertStatus(alert.status),
            description=alert.description,
            threshold=alert.threshold,
            current_value=alert.current_value,
            triggered_at=alert.triggered_at,
            acknowledged_by=alert.acknowledged_by,
            resolved_by=alert.resolved_by,
        )
        return model.validate()

    def validate_severity(self, severity: str) -> bool:
        """Check if severity is valid"""
        try:
            Severity(severity)
            return True
        except ValueError:
            return False

    def can_acknowledge(self, alert: AlertDTO) -> bool:
        """Check if alert can be acknowledged"""
        return alert.status in ["ACTIVE", "ACKNOWLEDGED"]

    def can_resolve(self, alert: AlertDTO) -> bool:
        """Check if alert can be resolved"""
        return alert.status != "RESOLVED"


class AnomalyValidator:
    """Anomaly detection validation logic"""

    def validate_anomaly(self, anomaly: AnomalyDetection) -> List[str]:
        """Validate anomaly"""
        return anomaly.validate()

    def is_high_confidence(self, anomaly_score: float) -> bool:
        """Check if anomaly has high confidence"""
        return anomaly_score >= 0.75

    def requires_immediate_action(self, anomaly: AnomalyDetection) -> bool:
        """Check if anomaly requires immediate action"""
        critical_severities = [Severity.CRITICAL, Severity.HIGH]
        return anomaly.severity in critical_severities and not anomaly.is_investigated

"""Monitoring Repository - Metric and alert persistence"""

from typing import Any, Dict, List
from src.domain.monitoring.contracts import (
    MonitoringRepository, MetricDTO, AlertDTO, AnomalyDTO
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class MetricRepositoryImpl(GenericJsonRepository[MetricDTO], MonitoringRepository):
    """Repository for storing and retrieving monitoring metrics"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_METRICS")

    def _to_dict(self, entity: MetricDTO) -> Dict[str, Any]:
        """Convert metric to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> MetricDTO:
        """Convert dict to metric"""
        return MetricDTO(**data)

    def _get_id(self, entity: MetricDTO) -> str:
        """Extract ID (metric_id) from entity"""
        return entity.metric_id

    # ============================================================================
    # METRIC-SPECIFIC METHODS
    # ============================================================================

    def find_by_name(self, metric_name: str) -> List[MetricDTO]:
        """Find metrics by name"""
        all_metrics = self.find_all()
        return [m for m in all_metrics if m.metric_name == metric_name]

    def find_by_type(self, metric_type: str) -> List[MetricDTO]:
        """Find metrics by type"""
        all_metrics = self.find_all()
        return [m for m in all_metrics if m.metric_type == metric_type]

    def find_enabled_metrics(self) -> List[MetricDTO]:
        """Find all enabled metrics"""
        all_metrics = self.find_all()
        return [m for m in all_metrics if m.is_enabled]

    def find_unhealthy_metrics(self) -> List[MetricDTO]:
        """Find metrics that exceed thresholds"""
        all_metrics = self.find_enabled_metrics()
        unhealthy = []

        for metric in all_metrics:
            # Check critical threshold
            if metric.threshold_critical is not None:
                if metric.value < metric.threshold_critical:
                    unhealthy.append(metric)
            # Check warning threshold
            elif metric.threshold_warning is not None:
                if metric.value < metric.threshold_warning:
                    unhealthy.append(metric)

        return unhealthy


class AlertRepositoryImpl(GenericJsonRepository[AlertDTO], MonitoringRepository):
    """Repository for storing and retrieving monitoring alerts"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_ALERTS")

    def _to_dict(self, entity: AlertDTO) -> Dict[str, Any]:
        """Convert alert to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> AlertDTO:
        """Convert dict to alert"""
        return AlertDTO(**data)

    def _get_id(self, entity: AlertDTO) -> str:
        """Extract ID (alert_id) from entity"""
        return entity.alert_id

    # ============================================================================
    # ALERT-SPECIFIC METHODS
    # ============================================================================

    def find_by_metric(self, metric_id: str) -> List[AlertDTO]:
        """Find all alerts for a metric"""
        all_alerts = self.find_all()
        return [a for a in all_alerts if a.metric_id == metric_id]

    def find_by_status(self, status: str) -> List[AlertDTO]:
        """Find alerts by status"""
        all_alerts = self.find_all()
        return [a for a in all_alerts if a.status == status]

    def find_by_severity(self, severity: str) -> List[AlertDTO]:
        """Find alerts by severity"""
        all_alerts = self.find_all()
        return [a for a in all_alerts if a.severity == severity]

    def find_active_alerts(self) -> List[AlertDTO]:
        """Find all active alerts"""
        return self.find_by_status("ACTIVE")

    def find_critical_alerts(self) -> List[AlertDTO]:
        """Find all critical severity alerts"""
        return self.find_by_severity("CRITICAL")

    def find_acknowledged_alerts(self) -> List[AlertDTO]:
        """Find all acknowledged alerts"""
        return self.find_by_status("ACKNOWLEDGED")

    def find_resolved_alerts(self) -> List[AlertDTO]:
        """Find all resolved alerts"""
        return self.find_by_status("RESOLVED")

    def count_active_by_severity(self) -> Dict[str, Any]:
        """Count active alerts by severity level"""
        active_alerts = self.find_active_alerts()
        counts = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
            "INFO": 0,
        }

        for alert in active_alerts:
            if alert.severity in counts:
                counts[alert.severity] += 1

        return counts


class AnomalyRepositoryImpl(GenericJsonRepository[AnomalyDTO], MonitoringRepository):
    """Repository for storing and retrieving anomalies"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_ANOMALIES")

    def _to_dict(self, entity: AnomalyDTO) -> Dict[str, Any]:
        """Convert anomaly to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> AnomalyDTO:
        """Convert dict to anomaly"""
        return AnomalyDTO(**data)

    def _get_id(self, entity: AnomalyDTO) -> str:
        """Extract ID (anomaly_id) from entity"""
        return entity.anomaly_id

    # ============================================================================
    # ANOMALY-SPECIFIC METHODS
    # ============================================================================

    def find_by_type(self, anomaly_type: str) -> List[AnomalyDTO]:
        """Find anomalies by type"""
        all_anomalies = self.find_all()
        return [a for a in all_anomalies if a.anomaly_type == anomaly_type]

    def find_by_entity(self, entity_name: str) -> List[AnomalyDTO]:
        """Find anomalies for an entity (user, role, etc)"""
        all_anomalies = self.find_all()
        return [a for a in all_anomalies if a.entity_name == entity_name]

    def find_by_severity(self, severity: str) -> List[AnomalyDTO]:
        """Find anomalies by severity"""
        all_anomalies = self.find_all()
        return [a for a in all_anomalies if a.severity == severity]

    def find_uninvestigated(self) -> List[AnomalyDTO]:
        """Find all uninvestigated anomalies"""
        all_anomalies = self.find_all()
        return [a for a in all_anomalies if not a.is_investigated]

    def find_high_confidence_anomalies(self, threshold: float = 0.75) -> List[AnomalyDTO]:
        """Find anomalies with high confidence score"""
        all_anomalies = self.find_all()
        return [a for a in all_anomalies if a.anomaly_score >= threshold]

    def count_by_severity(self) -> Dict[str, Any]:
        """Count anomalies by severity"""
        all_anomalies = self.find_all()
        counts = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
            "INFO": 0,
        }

        for anomaly in all_anomalies:
            if anomaly.severity in counts:
                counts[anomaly.severity] += 1

        return counts

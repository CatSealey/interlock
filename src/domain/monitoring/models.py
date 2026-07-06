"""Monitoring Domain Models - Core business logic encapsulated in entities"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class MetricType(str, Enum):
    """Valid metric types for monitoring"""
    COMPLIANCE_PERCENTAGE = "COMPLIANCE_PERCENTAGE"
    POLICY_ADHERENCE = "POLICY_ADHERENCE"
    ACCESS_ANOMALY = "ACCESS_ANOMALY"
    QUERY_EXECUTION = "QUERY_EXECUTION"
    ALERT_DELIVERY = "ALERT_DELIVERY"
    TASK_HEALTH = "TASK_HEALTH"


class Severity(str, Enum):
    """Alert severity levels"""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class AlertStatus(str, Enum):
    """Alert status"""
    ACTIVE = "ACTIVE"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    SUPPRESSED = "SUPPRESSED"


# ============================================================================
# DOMAIN MODELS
# ============================================================================

@dataclass(frozen=True)
class MonitoringMetric:
    """
    Core monitoring domain model - represents a governance metric.

    Encapsulates:
    - Metric metadata and value
    - Business rules (validation, thresholds)
    - Domain-specific behavior

    No dependencies on frameworks or external systems.
    """
    metric_id: str
    metric_name: str
    metric_type: MetricType
    value: float
    unit: Optional[str] = None
    description: Optional[str] = None
    measured_at: Optional[str] = None
    is_enabled: bool = True
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None

    # ============================================================================
    # BUSINESS RULES (encapsulated as methods)
    # ============================================================================

    def is_within_threshold(self) -> bool:
        """Check if metric value is within acceptable threshold"""
        if self.threshold_critical is not None:
            return self.value >= self.threshold_critical
        if self.threshold_warning is not None:
            return self.value >= self.threshold_warning
        return True

    def get_health_status(self) -> str:
        """Get health status based on thresholds"""
        if not self.is_within_threshold():
            if self.threshold_critical and self.value < self.threshold_critical:
                return "CRITICAL"
            return "WARNING"
        return "HEALTHY"

    def is_percentage(self) -> bool:
        """Check if metric is a percentage"""
        return self.metric_type in [MetricType.COMPLIANCE_PERCENTAGE, MetricType.POLICY_ADHERENCE]

    def is_anomaly_metric(self) -> bool:
        """Check if metric represents an anomaly"""
        return self.metric_type == MetricType.ACCESS_ANOMALY

    # ============================================================================
    # VALIDATION (business rule enforcement)
    # ============================================================================

    def validate(self) -> List[str]:
        """
        Validate metric against business rules.
        Returns list of errors (empty if valid).
        """
        errors = []

        # Rule 1: Value cannot be negative for percentage metrics
        if self.is_percentage() and self.value < 0:
            errors.append(f"Percentage metric '{self.metric_name}' cannot have negative value")

        # Rule 2: Percentage metrics must be 0-100
        if self.is_percentage() and self.value > 100:
            errors.append(f"Percentage metric '{self.metric_name}' cannot exceed 100")

        # Rule 3: Metric name cannot be empty
        if not self.metric_name or not self.metric_name.strip():
            errors.append("Metric name cannot be empty")

        # Rule 4: Metric ID cannot be empty
        if not self.metric_id or not self.metric_id.strip():
            errors.append("Metric ID cannot be empty")

        # Rule 5: Threshold validation
        if self.threshold_warning and self.threshold_critical:
            if self.is_percentage():
                if not (0 <= self.threshold_warning <= 100):
                    errors.append("Warning threshold must be between 0 and 100 for percentage metrics")
                if not (0 <= self.threshold_critical <= 100):
                    errors.append("Critical threshold must be between 0 and 100 for percentage metrics")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for persistence"""
        return {
            'METRIC_ID': self.metric_id,
            'METRIC_NAME': self.metric_name,
            'METRIC_TYPE': self.metric_type.value,
            'VALUE': self.value,
            'UNIT': self.unit,
            'DESCRIPTION': self.description,
            'MEASURED_AT': self.measured_at,
            'IS_ENABLED': self.is_enabled,
            'THRESHOLD_WARNING': self.threshold_warning,
            'THRESHOLD_CRITICAL': self.threshold_critical,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MonitoringMetric':
        """Create from dictionary"""
        return cls(
            metric_id=data['METRIC_ID'],
            metric_name=data['METRIC_NAME'],
            metric_type=MetricType(data['METRIC_TYPE']),
            value=data['VALUE'],
            unit=data.get('UNIT'),
            description=data.get('DESCRIPTION'),
            measured_at=data.get('MEASURED_AT'),
            is_enabled=data.get('IS_ENABLED', True),
            threshold_warning=data.get('THRESHOLD_WARNING'),
            threshold_critical=data.get('THRESHOLD_CRITICAL'),
        )


@dataclass(frozen=True)
class Alert:
    """
    Domain model for monitoring alerts.

    Represents a triggered alert based on metric thresholds or anomalies.
    """
    alert_id: str
    alert_name: str
    metric_id: str
    severity: Severity
    status: AlertStatus
    description: Optional[str] = None
    threshold: Optional[float] = None
    current_value: Optional[float] = None
    triggered_at: Optional[str] = None
    acknowledged_at: Optional[str] = None
    acknowledged_by: Optional[str] = None
    resolved_at: Optional[str] = None
    resolved_by: Optional[str] = None

    # ============================================================================
    # BUSINESS RULES
    # ============================================================================

    def is_critical(self) -> bool:
        """Check if alert is critical severity"""
        return self.severity == Severity.CRITICAL

    def is_active(self) -> bool:
        """Check if alert is currently active"""
        return self.status == AlertStatus.ACTIVE

    def can_be_acknowledged(self) -> bool:
        """Check if alert can be acknowledged"""
        return self.status in [AlertStatus.ACTIVE, AlertStatus.ACKNOWLEDGED]

    def can_be_resolved(self) -> bool:
        """Check if alert can be resolved"""
        return self.status != AlertStatus.RESOLVED

    def is_acknowledged(self) -> bool:
        """Check if alert has been acknowledged"""
        return self.status == AlertStatus.ACKNOWLEDGED

    def age_minutes(self) -> Optional[int]:
        """Get age of alert in minutes"""
        if not self.triggered_at:
            return None
        try:
            triggered = datetime.fromisoformat(self.triggered_at)
            age = datetime.now() - triggered
            return int(age.total_seconds() / 60)
        except (ValueError, TypeError):
            return None

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate alert against business rules"""
        errors = []

        # Rule 1: Alert name cannot be empty
        if not self.alert_name or not self.alert_name.strip():
            errors.append("Alert name cannot be empty")

        # Rule 2: Metric ID cannot be empty
        if not self.metric_id or not self.metric_id.strip():
            errors.append("Metric ID cannot be empty")

        # Rule 3: Alert ID cannot be empty
        if not self.alert_id or not self.alert_id.strip():
            errors.append("Alert ID cannot be empty")

        # Rule 4: Acknowledged status requires acknowledged_by
        if self.status == AlertStatus.ACKNOWLEDGED and not self.acknowledged_by:
            errors.append("Acknowledged alerts must have acknowledged_by set")

        # Rule 5: Resolved status requires resolved_by
        if self.status == AlertStatus.RESOLVED and not self.resolved_by:
            errors.append("Resolved alerts must have resolved_by set")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'ALERT_ID': self.alert_id,
            'ALERT_NAME': self.alert_name,
            'METRIC_ID': self.metric_id,
            'SEVERITY': self.severity.value,
            'STATUS': self.status.value,
            'DESCRIPTION': self.description,
            'THRESHOLD': self.threshold,
            'CURRENT_VALUE': self.current_value,
            'TRIGGERED_AT': self.triggered_at,
            'ACKNOWLEDGED_AT': self.acknowledged_at,
            'ACKNOWLEDGED_BY': self.acknowledged_by,
            'RESOLVED_AT': self.resolved_at,
            'RESOLVED_BY': self.resolved_by,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Alert':
        """Create from dictionary"""
        return cls(
            alert_id=data['ALERT_ID'],
            alert_name=data['ALERT_NAME'],
            metric_id=data['METRIC_ID'],
            severity=Severity(data['SEVERITY']),
            status=AlertStatus(data['STATUS']),
            description=data.get('DESCRIPTION'),
            threshold=data.get('THRESHOLD'),
            current_value=data.get('CURRENT_VALUE'),
            triggered_at=data.get('TRIGGERED_AT'),
            acknowledged_at=data.get('ACKNOWLEDGED_AT'),
            acknowledged_by=data.get('ACKNOWLEDGED_BY'),
            resolved_at=data.get('RESOLVED_AT'),
            resolved_by=data.get('RESOLVED_BY'),
        )


@dataclass(frozen=True)
class AnomalyDetection:
    """
    Domain model for anomaly detection.

    Represents detected anomalies in governance operations.
    """
    anomaly_id: str
    anomaly_type: str  # e.g., 'MIDNIGHT_LOGIN', 'PRIVILEGE_ESCALATION', 'FAILED_AUTH_ATTEMPTS'
    entity_name: str  # User, role, or system identifier
    severity: Severity
    detected_at: str
    anomaly_score: float  # 0.0 to 1.0
    details: Optional[str] = None
    is_investigated: bool = False
    investigation_notes: Optional[str] = None

    # ============================================================================
    # BUSINESS RULES
    # ============================================================================

    def is_high_confidence(self) -> bool:
        """Check if anomaly has high confidence score"""
        return self.anomaly_score >= 0.75

    def requires_investigation(self) -> bool:
        """Check if anomaly requires immediate investigation"""
        return self.severity in [Severity.CRITICAL, Severity.HIGH] and not self.is_investigated

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate anomaly"""
        errors = []

        # Rule 1: Anomaly score must be 0-1
        if not (0.0 <= self.anomaly_score <= 1.0):
            errors.append("Anomaly score must be between 0.0 and 1.0")

        # Rule 2: Entity name cannot be empty
        if not self.entity_name or not self.entity_name.strip():
            errors.append("Entity name cannot be empty")

        # Rule 3: Anomaly type cannot be empty
        if not self.anomaly_type or not self.anomaly_type.strip():
            errors.append("Anomaly type cannot be empty")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'ANOMALY_ID': self.anomaly_id,
            'ANOMALY_TYPE': self.anomaly_type,
            'ENTITY_NAME': self.entity_name,
            'SEVERITY': self.severity.value,
            'DETECTED_AT': self.detected_at,
            'ANOMALY_SCORE': self.anomaly_score,
            'DETAILS': self.details,
            'IS_INVESTIGATED': self.is_investigated,
            'INVESTIGATION_NOTES': self.investigation_notes,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AnomalyDetection':
        """Create from dictionary"""
        return cls(
            anomaly_id=data['ANOMALY_ID'],
            anomaly_type=data['ANOMALY_TYPE'],
            entity_name=data['ENTITY_NAME'],
            severity=Severity(data['SEVERITY']),
            detected_at=data['DETECTED_AT'],
            anomaly_score=data['ANOMALY_SCORE'],
            details=data.get('DETAILS'),
            is_investigated=data.get('IS_INVESTIGATED', False),
            investigation_notes=data.get('INVESTIGATION_NOTES'),
        )

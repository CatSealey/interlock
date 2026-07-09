"""Monitoring contracts - Protocols and DTOs for monitoring domain"""

from typing import Any, Protocol, List, Optional
from dataclasses import dataclass


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass(frozen=True)
class MetricDTO:
    """DTO for monitoring metric"""
    metric_id: str
    metric_name: str
    metric_type: str  # MetricType enum as string
    value: float
    unit: Optional[str] = None
    description: Optional[str] = None
    measured_at: Optional[str] = None
    is_enabled: bool = True
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None


@dataclass(frozen=True)
class AlertDTO:
    """DTO for monitoring alert"""
    alert_id: str
    alert_name: str
    metric_id: str
    severity: str  # Severity enum as string
    status: str  # AlertStatus enum as string
    threshold: Optional[float] = None
    current_value: Optional[float] = None
    description: Optional[str] = None
    triggered_at: Optional[str] = None
    acknowledged_by: Optional[str] = None
    resolved_by: Optional[str] = None


@dataclass(frozen=True)
class AnomalyDTO:
    """DTO for anomaly detection"""
    anomaly_id: str
    anomaly_type: str
    entity_name: str
    severity: str  # Severity enum as string
    detected_at: str
    anomaly_score: float
    details: Optional[str] = None
    is_investigated: bool = False
    investigation_notes: Optional[str] = None


# ============================================================================
# REPOSITORY PROTOCOLS
# ============================================================================

class MonitoringRepository(Protocol):
    """Repository protocol for monitoring data persistence"""

    def save(self, entity: Any) -> Any:
        """Save monitoring item"""
        ...

    def find_all(self) -> List[Any]:
        """Find all monitoring items"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[Any]:
        """Find monitoring item by ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete monitoring item by ID"""
        ...


# ============================================================================
# VALIDATOR PROTOCOLS
# ============================================================================

class MonitoringValidator(Protocol):
    """Validator protocol for monitoring"""

    def validate_metric(self, metric: 'MetricDTO') -> List[str]:
        """Validate metric"""
        ...

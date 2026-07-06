"""Monitoring data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class MetricTransformer(TableDataTransformer):
    """Transform monitoring metrics to table data."""

    def transform(self, metrics: List[Dict]) -> List[Dict[str, str]]:
        """Convert metrics to table format."""
        return [
            {
                "📊 Name": metric.get('metric_name', '—'),
                "📈 Type": metric.get('metric_type', '—'),
                "🔢 Value": str(metric.get('value', '—')),
                "📏 Unit": metric.get('unit', '—'),
                "⚠️  Warning Threshold": str(metric.get('threshold_warning', '—')),
                "🔴 Critical Threshold": str(metric.get('threshold_critical', '—')),
                "✅ Status": self._get_metric_status(
                    metric.get('value'),
                    metric.get('threshold_critical')
                ),
                "🔧 Enabled": "Yes" if metric.get('is_enabled', True) else "No",
            }
            for metric in metrics
        ]

    @staticmethod
    def _get_metric_status(value: Optional[float], threshold: Optional[float]) -> str:
        """Get health status for metric."""
        if threshold is None or value is None:
            return "ℹ️ N/A"
        if value < threshold:
            return "🔴 CRITICAL"
        return "✅ HEALTHY"


class AlertTransformer(TableDataTransformer):
    """Transform alerts to table data."""

    def transform(self, alerts: List[Dict]) -> List[Dict[str, str]]:
        """Convert alerts to table format."""
        return [
            {
                "🔔 Name": alert.get('alert_name', '—'),
                "📊 Metric": alert.get('metric_id', '—'),
                "🎚️  Severity": self._format_severity(alert.get('severity', '')),
                "📊 Status": self._format_status(alert.get('status', '')),
                "🔢 Threshold": str(alert.get('threshold', '—')),
                "📝 Description": alert.get('description', '—')[:50] + "..." if alert.get('description') and len(alert.get('description', '')) > 50 else alert.get('description', '—'),
            }
            for alert in alerts
        ]

    @staticmethod
    def _format_severity(severity: str) -> str:
        """Format severity with emoji."""
        emoji_map = {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MEDIUM": "🟡",
            "LOW": "🔵",
            "INFO": "ℹ️",
        }
        return f"{emoji_map.get(severity, '')} {severity}"

    @staticmethod
    def _format_status(status: str) -> str:
        """Format status with emoji."""
        emoji_map = {
            "ACTIVE": "🔴 Active",
            "ACKNOWLEDGED": "🟡 Acknowledged",
            "RESOLVED": "✅ Resolved",
            "SUPPRESSED": "🔇 Suppressed",
        }
        return emoji_map.get(status, status)


class AnomalyTransformer(TableDataTransformer):
    """Transform anomalies to table data."""

    def transform(self, anomalies: List[Dict]) -> List[Dict[str, str]]:
        """Convert anomalies to table format."""
        return [
            {
                "🔍 Type": anomaly.get('anomaly_type', '—'),
                "🎯 Confidence": f"{anomaly.get('anomaly_score', 0)*100:.1f}%",
                "🎚️  Severity": self._format_severity(anomaly.get('severity', '')),
                "📝 Details": anomaly.get('details', '—')[:40] + "..." if anomaly.get('details') and len(anomaly.get('details', '')) > 40 else anomaly.get('details', '—'),
                "👁️  Investigated": "Yes" if anomaly.get('is_investigated', False) else "No",
            }
            for anomaly in anomalies
        ]

    @staticmethod
    def _format_severity(severity: str) -> str:
        """Format severity with emoji."""
        emoji_map = {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MEDIUM": "🟡",
            "LOW": "🔵",
            "INFO": "ℹ️",
        }
        return f"{emoji_map.get(severity, '')} {severity}"

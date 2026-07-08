"""Monitoring rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Optional, Any, Dict, List, Union
import streamlit as st


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.use_container_width = use_container_width

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width='stretch' if self.use_container_width else 'content',
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Dict[str, Any]) -> None:
        """Render detail view for an item."""
        pass


class MetricDetailRenderer(DetailRenderer):
    """Render metric detail views."""

    def render_detail(self, metric: Dict) -> None:
        """Render metric details."""
        st.subheader(f"📊 {metric.get('metric_name', 'Metric')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Type", metric.get('metric_type', '—'))
        with col2:
            st.metric("Value", metric.get('value', '—'))
        with col3:
            st.metric("Unit", metric.get('unit', '—'))

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Warning Threshold", metric.get('threshold_warning', '—'))
        with col2:
            st.metric("Critical Threshold", metric.get('threshold_critical', '—'))

        if metric.get('description'):
            st.markdown(f"**Description:** {metric.get('description')}")

        st.metric("Status", "Enabled" if metric.get('is_enabled', True) else "Disabled")


class AlertDetailRenderer(DetailRenderer):
    """Render alert detail views."""

    def render_detail(self, alert: Dict) -> None:
        """Render alert details."""
        st.subheader(f"🔔 {alert.get('alert_name', 'Alert')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Metric ID", alert.get('metric_id', '—')[:20])
        with col2:
            st.metric("Severity", alert.get('severity', '—'))
        with col3:
            st.metric("Status", alert.get('status', '—'))

        st.metric("Threshold", alert.get('threshold', '—'))

        if alert.get('description'):
            st.markdown(f"**Description:** {alert.get('description')}")


class AnomalyDetailRenderer(DetailRenderer):
    """Render anomaly detail views."""

    def render_detail(self, anomaly: Dict) -> None:
        """Render anomaly details."""
        st.subheader(f"🔍 {anomaly.get('anomaly_type', 'Anomaly')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Type", anomaly.get('anomaly_type', '—'))
        with col2:
            st.metric("Confidence", f"{anomaly.get('anomaly_score', 0)*100:.1f}%")
        with col3:
            st.metric("Severity", anomaly.get('severity', '—'))

        if anomaly.get('details'):
            st.markdown(f"**Details:** {anomaly.get('details')}")

        st.metric("Investigated", "Yes" if anomaly.get('is_investigated', False) else "No")

        if anomaly.get('investigation_notes'):
            st.markdown(f"**Investigation Notes:** {anomaly.get('investigation_notes')}")


class HealthScoreDetailRenderer(DetailRenderer):
    """Render health score detail views."""

    def render_detail(self, health_data: Dict) -> None:
        """Render health score details."""
        st.subheader("🏥 System Health Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Overall Health",
                f"{health_data.get('health_score', 0):.1f}%",
            )

        with col2:
            st.metric(
                "Status",
                health_data.get('health_status', 'UNKNOWN'),
            )

        with col3:
            critical_issues = health_data.get('critical_issues', {})
            st.metric(
                "Active Alerts",
                critical_issues.get('active_alerts', 0),
            )

        with col4:
            st.metric(
                "Critical Issues",
                critical_issues.get('critical_alerts', 0),
            )

        # Status message
        status = health_data.get('health_status', 'UNKNOWN')
        if status == "EXCELLENT":
            st.success(f"✅ **Health Status: {status}** - Excellent system health")
        elif status == "GOOD":
            st.info(f"ℹ️ **Health Status: {status}** - Good system health")
        elif status == "FAIR":
            st.warning(f"⚠️ **Health Status: {status}** - Review recommended")
        else:
            st.error(f"🔴 **Health Status: {status}** - Immediate action required")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Dict[str, Union[str, float, bool, None]]:
        """Render form and return submitted data."""
        pass


class MetricFormRenderer(FormRenderer):
    """Render metric creation form."""

    def render_form(self, metric_types: Optional[List[str]] = None, **kwargs) -> Dict[str, Any]:
        """Render metric form fields."""
        if metric_types is None:
            metric_types = ["COUNTER", "GAUGE", "HISTOGRAM", "SUMMARY"]

        col1, col2 = st.columns(2)

        with col1:
            metric_name = st.text_input(
                "Metric Name",
                placeholder="e.g., RBAC Drift Score",
                key=kwargs.get("metric_name_key", "metric_name"),
            )

            metric_type = st.selectbox(
                "Metric Type",
                options=metric_types,
                key=kwargs.get("metric_type_key", "metric_type"),
            )

        with col2:
            value = st.number_input(
                "Metric Value",
                min_value=0.0,
                value=0.0,
                key=kwargs.get("value_key", "value"),
            )

            unit = st.text_input(
                "Unit (optional)",
                placeholder="e.g., %, ms, count",
                key=kwargs.get("unit_key", "unit"),
            )

        description = st.text_area(
            "Description (optional)",
            placeholder="What does this metric measure?",
            height=80,
            key=kwargs.get("description_key", "description"),
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            threshold_warning = st.number_input(
                "Warning Threshold",
                value=None,
                key=kwargs.get("threshold_warning_key", "threshold_warning"),
            )

        with col2:
            threshold_critical = st.number_input(
                "Critical Threshold",
                value=None,
                key=kwargs.get("threshold_critical_key", "threshold_critical"),
            )

        with col3:
            is_enabled = st.checkbox(
                "Enabled",
                value=True,
                key=kwargs.get("enabled_key", "enabled"),
            )

        return {
            "metric_name": metric_name,
            "metric_type": metric_type,
            "value": value,
            "unit": unit if unit else None,
            "description": description if description else None,
            "threshold_warning": threshold_warning,
            "threshold_critical": threshold_critical,
            "is_enabled": is_enabled,
        }


class AlertFormRenderer(FormRenderer):
    """Render alert creation form."""

    def render_form(self, severities: Optional[List[str]] = None, metrics: List[str] = None, **kwargs) -> Dict[str, Any]:
        """Render alert form fields."""
        if severities is None:
            severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
        if metrics is None:
            metrics = []

        col1, col2 = st.columns(2)

        with col1:
            alert_name = st.text_input(
                "Alert Name",
                placeholder="e.g., RBAC Drift Detected",
                key=kwargs.get("alert_name_key", "alert_name"),
            )

            metric_id = st.selectbox(
                "Associated Metric",
                options=metrics,
                key=kwargs.get("metric_id_key", "metric_id"),
            ) if metrics else None

        with col2:
            severity = st.selectbox(
                "Severity",
                options=severities,
                key=kwargs.get("severity_key", "severity"),
            )

            threshold = st.number_input(
                "Trigger Threshold",
                value=None,
                key=kwargs.get("threshold_key", "threshold"),
            )

        description = st.text_area(
            "Alert Description",
            placeholder="What should be done when this alert triggers?",
            height=80,
            key=kwargs.get("description_key", "description"),
        )

        return {
            "alert_name": alert_name,
            "metric_id": metric_id,
            "severity": severity,
            "threshold": threshold,
            "description": description if description else None,
        }


class AnomalyFormRenderer(FormRenderer):
    """Render anomaly detection configuration form."""

    def render_form(self, anomaly_types: Optional[List[str]] = None, severities: List[str] = None, **kwargs) -> Dict[str, Any]:
        """Render anomaly form fields."""
        if anomaly_types is None:
            anomaly_types = ["STATISTICAL", "RULE_BASED", "ML_BASED"]
        if severities is None:
            severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]

        col1, col2 = st.columns(2)

        with col1:
            anomaly_type = st.selectbox(
                "Anomaly Type",
                options=anomaly_types,
                key=kwargs.get("anomaly_type_key", "anomaly_type"),
            )

            confidence_threshold = st.slider(
                "Confidence Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.75,
                step=0.05,
                key=kwargs.get("confidence_key", "confidence"),
            )

        with col2:
            severity = st.selectbox(
                "Alert Severity",
                options=severities,
                key=kwargs.get("severity_key", "severity"),
            )

            is_enabled = st.checkbox(
                "Enabled",
                value=True,
                key=kwargs.get("enabled_key", "enabled"),
            )

        description = st.text_area(
            "Description",
            placeholder="How should this anomaly be detected?",
            height=80,
            key=kwargs.get("description_key", "description"),
        )

        return {
            "anomaly_type": anomaly_type,
            "confidence_threshold": confidence_threshold,
            "severity": severity,
            "is_enabled": is_enabled,
            "description": description if description else None,
        }

"""Monitoring Form Component - UI for monitoring metric and alert creation (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

import streamlit as st
from typing import Optional, List, Dict, Any
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.monitoring.renderers import (
    FormRenderer,
    MetricFormRenderer,
    AlertFormRenderer,
    AnomalyFormRenderer,
)


class MetricForm(BaseComponent):
    """Form for creating monitoring metrics - dependency injection pattern."""

    def __init__(
        self,
        metric_types: Optional[List[str]] = None,
        key_prefix: str = "metric",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.metric_types = metric_types or ["COUNTER", "GAUGE", "HISTOGRAM", "SUMMARY"]
        self.renderer = renderer or MetricFormRenderer()

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                metric_types=self.metric_types,
                metric_name_key=self._get_key("name"),
                metric_type_key=self._get_key("type"),
                value_key=self._get_key("value"),
                unit_key=self._get_key("unit"),
                description_key=self._get_key("description"),
                threshold_warning_key=self._get_key("warning"),
                threshold_critical_key=self._get_key("critical"),
                enabled_key=self._get_key("enabled"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Metric", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return {
                    "metric_name": form_data["metric_name"],
                    "metric_type": form_data["metric_type"],
                    "value": form_data["value"],
                    "unit": form_data["unit"],
                    "description": form_data["description"],
                    "threshold_warning": form_data["threshold_warning"],
                    "threshold_critical": form_data["threshold_critical"],
                    "is_enabled": form_data["is_enabled"],
                }

        return None


class AlertForm(BaseComponent):
    """Form for creating alerts - dependency injection pattern."""

    def __init__(
        self,
        severities: Optional[List[str]] = None,
        metrics: Optional[List[str]] = None,
        key_prefix: str = "alert",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.severities = severities or ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
        self.metrics = metrics or []
        self.renderer = renderer or AlertFormRenderer()

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                severities=self.severities,
                metrics=self.metrics,
                alert_name_key=self._get_key("name"),
                metric_id_key=self._get_key("metric"),
                severity_key=self._get_key("severity"),
                threshold_key=self._get_key("threshold"),
                description_key=self._get_key("description"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Alert", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return {
                    "alert_name": form_data["alert_name"],
                    "metric_id": form_data["metric_id"],
                    "severity": form_data["severity"],
                    "threshold": form_data["threshold"],
                    "description": form_data["description"],
                }

        return None


class AnomalyForm(BaseComponent):
    """Form for anomaly detection configuration - dependency injection pattern."""

    def __init__(
        self,
        anomaly_types: Optional[List[str]] = None,
        severities: Optional[List[str]] = None,
        key_prefix: str = "anomaly",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.anomaly_types = anomaly_types or ["STATISTICAL", "RULE_BASED", "ML_BASED"]
        self.severities = severities or ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
        self.renderer = renderer or AnomalyFormRenderer()

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                anomaly_types=self.anomaly_types,
                severities=self.severities,
                anomaly_type_key=self._get_key("type"),
                confidence_key=self._get_key("confidence"),
                severity_key=self._get_key("severity"),
                enabled_key=self._get_key("enabled"),
                description_key=self._get_key("description"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Configure Anomaly Detection", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return {
                    "anomaly_type": form_data["anomaly_type"],
                    "confidence_threshold": form_data["confidence_threshold"],
                    "severity": form_data["severity"],
                    "is_enabled": form_data["is_enabled"],
                    "description": form_data["description"],
                }

        return None


class AlertConfigurationForm(BaseComponent):
    """Form for alert routing and configuration - dependency injection pattern."""

    def __init__(self, key_prefix: str = "alert_config"):
        super().__init__(key_prefix)

    def render(self) -> Optional[Dict[str, Any]]:
        """Render alert configuration form."""
        with st.form(f"{self.key_prefix}_form"):
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Monitoring Frequency")
                monitoring_frequency = st.selectbox(
                    "Check Frequency",
                    options=["Hourly", "Every 4 hours", "Daily", "Weekly"],
                    key=self._get_key("frequency"),
                )

                enable_digest = st.checkbox(
                    "Enable Digest Mode",
                    value=False,
                    help="Batch alerts into daily email",
                    key=self._get_key("digest"),
                )

            with col2:
                st.subheader("Quiet Hours")
                quiet_start = st.time_input(
                    "Start Time",
                    key=self._get_key("quiet_start"),
                )

                quiet_end = st.time_input(
                    "End Time",
                    key=self._get_key("quiet_end"),
                )

            st.subheader("Severity Thresholds")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                failed_login_threshold = st.slider(
                    "Failed Logins",
                    min_value=1,
                    max_value=10,
                    value=5,
                    key=self._get_key("failed_login"),
                )

            with col2:
                task_failure_threshold = st.slider(
                    "Task Failures",
                    min_value=1,
                    max_value=5,
                    value=2,
                    key=self._get_key("task_failure"),
                )

            with col3:
                alert_fatigue_threshold = st.slider(
                    "Alert Fatigue",
                    min_value=50,
                    max_value=200,
                    value=100,
                    key=self._get_key("alert_fatigue"),
                )

            with col4:
                staleness_threshold = st.slider(
                    "Data Staleness (hrs)",
                    min_value=1,
                    max_value=48,
                    value=24,
                    key=self._get_key("staleness"),
                )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Save Configuration", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted:
                return {
                    "monitoring_frequency": monitoring_frequency,
                    "enable_digest": enable_digest,
                    "quiet_start": str(quiet_start),
                    "quiet_end": str(quiet_end),
                    "failed_login_threshold": failed_login_threshold,
                    "task_failure_threshold": task_failure_threshold,
                    "alert_fatigue_threshold": alert_fatigue_threshold,
                    "staleness_threshold": staleness_threshold,
                }

        return None

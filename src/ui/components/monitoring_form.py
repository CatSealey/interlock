"""Monitoring Form Component - UI for monitoring metric and alert creation"""

import streamlit as st
from typing import Optional
from src.ui.components.base import UIComponent


class MetricForm(UIComponent):
    """Form component for creating monitoring metrics"""

    def __init__(self, metric_types: list):
        self.metric_types = metric_types

    def render(self, key_prefix: str = "metric") -> dict:
        """
        Render metric creation form.

        Returns:
            Dictionary with form data
        """
        st.subheader("Create Monitoring Metric")

        col1, col2 = st.columns(2)

        with col1:
            metric_name = st.text_input(
                "Metric Name",
                placeholder="e.g., RBAC Drift Score",
                key=f"{key_prefix}_name",
            )

            metric_type = st.selectbox(
                "Metric Type",
                options=self.metric_types,
                key=f"{key_prefix}_type",
            )

        with col2:
            value = st.number_input(
                "Metric Value",
                min_value=0.0,
                value=0.0,
                key=f"{key_prefix}_value",
            )

            unit = st.text_input(
                "Unit (optional)",
                placeholder="e.g., %, ms, count",
                key=f"{key_prefix}_unit",
            )

        description = st.text_area(
            "Description (optional)",
            placeholder="What does this metric measure?",
            height=80,
            key=f"{key_prefix}_description",
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            threshold_warning = st.number_input(
                "Warning Threshold",
                value=None,
                key=f"{key_prefix}_threshold_warning",
            )

        with col2:
            threshold_critical = st.number_input(
                "Critical Threshold",
                value=None,
                key=f"{key_prefix}_threshold_critical",
            )

        with col3:
            is_enabled = st.checkbox(
                "Enabled",
                value=True,
                key=f"{key_prefix}_enabled",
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


class AlertForm(UIComponent):
    """Form component for creating alerts"""

    def __init__(self, severities: list, metrics: list):
        self.severities = severities
        self.metrics = metrics

    def render(self, key_prefix: str = "alert") -> dict:
        """
        Render alert creation form.

        Returns:
            Dictionary with form data
        """
        st.subheader("Create Alert")

        col1, col2 = st.columns(2)

        with col1:
            alert_name = st.text_input(
                "Alert Name",
                placeholder="e.g., RBAC Drift Detected",
                key=f"{key_prefix}_name",
            )

            metric_id = st.selectbox(
                "Associated Metric",
                options=self.metrics,
                key=f"{key_prefix}_metric",
            )

        with col2:
            severity = st.selectbox(
                "Severity",
                options=self.severities,
                key=f"{key_prefix}_severity",
            )

            threshold = st.number_input(
                "Trigger Threshold",
                value=None,
                key=f"{key_prefix}_threshold",
            )

        description = st.text_area(
            "Alert Description",
            placeholder="What should be done when this alert triggers?",
            height=80,
            key=f"{key_prefix}_description",
        )

        return {
            "alert_name": alert_name,
            "metric_id": metric_id,
            "severity": severity,
            "threshold": threshold,
            "description": description if description else None,
        }


class AnomalyForm(UIComponent):
    """Form component for anomaly detection configuration"""

    def __init__(self, anomaly_types: list, severities: list):
        self.anomaly_types = anomaly_types
        self.severities = severities

    def render(self, key_prefix: str = "anomaly") -> dict:
        """
        Render anomaly detection form.

        Returns:
            Dictionary with form data
        """
        st.subheader("Configure Anomaly Detection")

        col1, col2 = st.columns(2)

        with col1:
            anomaly_type = st.selectbox(
                "Anomaly Type",
                options=self.anomaly_types,
                key=f"{key_prefix}_type",
            )

            confidence_threshold = st.slider(
                "Confidence Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.75,
                step=0.05,
                key=f"{key_prefix}_confidence",
            )

        with col2:
            severity = st.selectbox(
                "Alert Severity",
                options=self.severities,
                key=f"{key_prefix}_severity",
            )

            is_enabled = st.checkbox(
                "Enabled",
                value=True,
                key=f"{key_prefix}_enabled",
            )

        description = st.text_area(
            "Description",
            placeholder="How should this anomaly be detected?",
            height=80,
            key=f"{key_prefix}_description",
        )

        return {
            "anomaly_type": anomaly_type,
            "confidence_threshold": confidence_threshold,
            "severity": severity,
            "is_enabled": is_enabled,
            "description": description if description else None,
        }


class AlertConfigurationForm(UIComponent):
    """Form component for alert routing and configuration"""

    def render(self, key_prefix: str = "alert_config") -> dict:
        """
        Render alert configuration form.

        Returns:
            Dictionary with configuration data
        """
        st.subheader("Alert Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Monitoring Frequency")
            monitoring_frequency = st.selectbox(
                "Check Frequency",
                options=["Hourly", "Every 4 hours", "Daily", "Weekly"],
                key=f"{key_prefix}_frequency",
            )

            enable_digest = st.checkbox(
                "Enable Digest Mode",
                value=False,
                help="Batch alerts into daily email",
                key=f"{key_prefix}_digest",
            )

        with col2:
            st.subheader("Quiet Hours")
            quiet_start = st.time_input(
                "Start Time",
                key=f"{key_prefix}_quiet_start",
            )

            quiet_end = st.time_input(
                "End Time",
                key=f"{key_prefix}_quiet_end",
            )

        st.subheader("Severity Thresholds")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            failed_login_threshold = st.slider(
                "Failed Logins",
                min_value=1,
                max_value=10,
                value=5,
                key=f"{key_prefix}_failed_login",
            )

        with col2:
            task_failure_threshold = st.slider(
                "Task Failures",
                min_value=1,
                max_value=5,
                value=2,
                key=f"{key_prefix}_task_failure",
            )

        with col3:
            alert_fatigue_threshold = st.slider(
                "Alert Fatigue",
                min_value=50,
                max_value=200,
                value=100,
                key=f"{key_prefix}_alert_fatigue",
            )

        with col4:
            staleness_threshold = st.slider(
                "Data Staleness (hrs)",
                min_value=1,
                max_value=48,
                value=24,
                key=f"{key_prefix}_staleness",
            )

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

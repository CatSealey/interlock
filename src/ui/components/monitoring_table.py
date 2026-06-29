"""Monitoring Table Component - UI for displaying monitoring data"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Optional
from src.ui.components.base import UIComponent


class MetricTable(UIComponent):
    """Table component for displaying monitoring metrics"""

    def render(self, metrics: List[Dict], key_prefix: str = "metric_table") -> Optional[str]:
        """
        Render metrics table.

        Args:
            metrics: List of metric dictionaries
            key_prefix: Prefix for Streamlit keys

        Returns:
            Selected metric ID or None
        """
        if not metrics:
            st.info("No metrics found")
            return None

        # Convert to dataframe
        df = pd.DataFrame(metrics)

        # Format for display
        if 'value' in df.columns and 'threshold_critical' in df.columns:
            df['Status'] = df.apply(
                lambda row: self._get_metric_status(row['value'], row.get('threshold_critical')),
                axis=1
            )

        # Display table
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Selection
        metric_ids = [m['metric_id'] for m in metrics]
        selected_id = st.selectbox(
            "Select Metric for Details",
            options=metric_ids,
            key=f"{key_prefix}_select",
        )

        return selected_id

    @staticmethod
    def _get_metric_status(value: float, threshold: Optional[float]) -> str:
        """Get health status for metric"""
        if threshold is None:
            return "✅ OK"
        if value < threshold:
            return "🔴 CRITICAL"
        return "✅ HEALTHY"


class AlertTable(UIComponent):
    """Table component for displaying alerts"""

    def render(
        self,
        alerts: List[Dict],
        key_prefix: str = "alert_table",
        show_actions: bool = True,
    ) -> Dict:
        """
        Render alerts table.

        Args:
            alerts: List of alert dictionaries
            key_prefix: Prefix for Streamlit keys
            show_actions: Whether to show action buttons

        Returns:
            Dictionary with selected alert and action
        """
        if not alerts:
            st.info("No alerts found")
            return {"alert_id": None, "action": None}

        # Convert to dataframe
        df = pd.DataFrame(alerts)

        # Add severity coloring
        if 'severity' in df.columns:
            df['Severity'] = df['severity'].apply(self._format_severity)

        # Format status
        if 'status' in df.columns:
            df['Status'] = df['status'].apply(self._format_status)

        # Display table
        st.dataframe(df, use_container_width=True, hide_index=True)

        if not show_actions:
            return {"alert_id": None, "action": None}

        # Actions
        st.divider()

        col1, col2, col3 = st.columns(3)

        alert_id = st.selectbox(
            "Select Alert",
            options=[a['alert_id'] for a in alerts],
            key=f"{key_prefix}_select",
        )

        with col1:
            if st.button("✅ Acknowledge", key=f"{key_prefix}_acknowledge"):
                return {"alert_id": alert_id, "action": "acknowledge"}

        with col2:
            if st.button("✔️ Resolve", key=f"{key_prefix}_resolve"):
                return {"alert_id": alert_id, "action": "resolve"}

        with col3:
            if st.button("🔇 Suppress", key=f"{key_prefix}_suppress"):
                return {"alert_id": alert_id, "action": "suppress"}

        return {"alert_id": alert_id, "action": None}

    @staticmethod
    def _format_severity(severity: str) -> str:
        """Format severity with emoji"""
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
        """Format status with emoji"""
        emoji_map = {
            "ACTIVE": "🔴 Active",
            "ACKNOWLEDGED": "🟡 Acknowledged",
            "RESOLVED": "✅ Resolved",
            "SUPPRESSED": "🔇 Suppressed",
        }
        return emoji_map.get(status, status)


class AnomalyTable(UIComponent):
    """Table component for displaying anomalies"""

    def render(
        self,
        anomalies: List[Dict],
        key_prefix: str = "anomaly_table",
        show_actions: bool = True,
    ) -> Dict:
        """
        Render anomalies table.

        Args:
            anomalies: List of anomaly dictionaries
            key_prefix: Prefix for Streamlit keys
            show_actions: Whether to show action buttons

        Returns:
            Dictionary with selected anomaly and action
        """
        if not anomalies:
            st.info("No anomalies found")
            return {"anomaly_id": None, "action": None}

        # Convert to dataframe
        df = pd.DataFrame(anomalies)

        # Format confidence as percentage
        if 'anomaly_score' in df.columns:
            df['Confidence'] = df['anomaly_score'].apply(lambda x: f"{x*100:.1f}%")

        # Format severity
        if 'severity' in df.columns:
            df['Severity'] = df['severity'].apply(self._format_severity)

        # Display table
        st.dataframe(df, use_container_width=True, hide_index=True)

        if not show_actions:
            return {"anomaly_id": None, "action": None}

        # Actions
        st.divider()

        col1, col2 = st.columns(2)

        anomaly_id = st.selectbox(
            "Select Anomaly",
            options=[a['anomaly_id'] for a in anomalies],
            key=f"{key_prefix}_select",
        )

        with col1:
            investigation_notes = st.text_area(
                "Investigation Notes",
                key=f"{key_prefix}_notes",
            )

        with col2:
            if st.button("🔍 Mark Investigated", key=f"{key_prefix}_investigate"):
                return {
                    "anomaly_id": anomaly_id,
                    "action": "investigate",
                    "notes": investigation_notes,
                }

        return {
            "anomaly_id": anomaly_id,
            "action": None,
        }

    @staticmethod
    def _format_severity(severity: str) -> str:
        """Format severity with emoji"""
        emoji_map = {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MEDIUM": "🟡",
            "LOW": "🔵",
            "INFO": "ℹ️",
        }
        return f"{emoji_map.get(severity, '')} {severity}"


class HealthScoreCard(UIComponent):
    """Card component for displaying health score"""

    def render(
        self,
        health_score: float,
        health_status: str,
        critical_issues: Dict,
        key_prefix: str = "health_score",
    ) -> None:
        """
        Render health score card.

        Args:
            health_score: Health score 0-100
            health_status: Health status (EXCELLENT, GOOD, FAIR, POOR)
            critical_issues: Dictionary of critical issue counts
            key_prefix: Prefix for Streamlit keys
        """
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Overall Health",
                f"{health_score:.1f}%",
                help=f"Status: {health_status}",
            )

        with col2:
            st.metric(
                "Unhealthy Metrics",
                critical_issues.get("unhealthy_metrics", 0),
                help="Metrics outside thresholds",
            )

        with col3:
            st.metric(
                "Active Alerts",
                critical_issues.get("active_alerts", 0),
                help="Currently active alerts",
            )

        with col4:
            st.metric(
                "Critical Issues",
                critical_issues.get("critical_alerts", 0),
                help="Critical severity alerts",
            )

        # Status message
        if health_status == "EXCELLENT":
            st.success(f"✅ **Health Status: {health_status}** - Excellent governance health")
        elif health_status == "GOOD":
            st.info(f"ℹ️ **Health Status: {health_status}** - Good governance health")
        elif health_status == "FAIR":
            st.warning(f"⚠️ **Health Status: {health_status}** - Review recommended")
        else:
            st.error(f"🔴 **Health Status: {health_status}** - Immediate action required")

"""Monitoring Table Component - UI for displaying monitoring data (SOLID-compliant refactor)

Architecture:
- Transformers: Convert DTOs → display format (SRP)
- Renderers: Render display format → UI (OCP/DIP)
- Components: Orchestrate transformers + renderers (LSP)

Benefits:
- ✓ Single responsibility: each class has one reason to change
- ✓ Open for extension: new renderers don't modify existing code
- ✓ Liskov compliant: all render() methods consistent
- ✓ No interface bloat: interfaces focused on actual needs
- ✓ Testable: can mock renderers without Streamlit
"""

import streamlit as st
from typing import List, Dict, Optional, Any
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.monitoring.transformers import (
    TableDataTransformer,
    MetricTransformer,
    AlertTransformer,
    AnomalyTransformer,
)
from src.ui.components.domains.monitoring.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    MetricDetailRenderer,
    AlertDetailRenderer,
    AnomalyDetailRenderer,
    HealthScoreDetailRenderer,
)


class MetricTable(BaseComponent):
    """Display monitoring metrics - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "metric_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or MetricTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or MetricDetailRenderer()

    def render(self, metrics: List[Dict[str, Any]]) -> Optional[str]:
        """Render table of monitoring metrics."""
        if not metrics:
            st.info("No metrics found")
            return None

        col1, col2 = st.columns([3, 1])

        with col1:
            search = st.text_input(
                "Search metrics",
                placeholder="Filter by name...",
                key=self._get_key("search"),
            )

        with col2:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter metrics
        filtered_metrics = self._get_filtered_metrics(metrics, search, show_disabled)

        if not filtered_metrics:
            st.warning("No metrics match filters")
            return None

        # Transform and render
        table_data = self.transformer.transform(filtered_metrics)
        self.table_renderer.render_table(table_data)

        # Selection
        metric_names = [m.get('metric_name', '—') for m in filtered_metrics]
        selected_name = st.selectbox(
            "Select Metric for Details",
            options=metric_names,
            key=self._get_key("select"),
        )

        return selected_name

    def render_detailed(self, metric: Dict[str, Any]) -> None:
        """Render detailed view of metric."""
        self.detail_renderer.render_detail(metric)

    @staticmethod
    def _get_filtered_metrics(
        metrics: List[Dict[str, Any]],
        search: str = "",
        show_disabled: bool = False,
    ) -> List[Dict[str, Any]]:
        """Filter metrics based on criteria."""
        return [
            m
            for m in metrics
            if (not search or search.lower() in m.get('metric_name', '').lower())
            and (show_disabled or m.get('is_enabled', True))
        ]


class AlertTable(BaseComponent):
    """Display alerts - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "alert_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or AlertTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AlertDetailRenderer()

    def render(
        self,
        alerts: List[Dict[str, Any]],
        show_actions: bool = True,
    ) -> Dict[str, Any]:
        """Render alerts table."""
        if not alerts:
            st.info("No alerts found")
            return {"alert_id": None, "action": None}

        col1, col2 = st.columns([3, 1])

        with col1:
            search = st.text_input(
                "Search alerts",
                placeholder="Filter by name...",
                key=self._get_key("search"),
            )

        with col2:
            severity_filter = st.multiselect(
                "Severity",
                options=["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"],
                default=["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"],
                key=self._get_key("severity"),
            )

        # Filter alerts
        filtered_alerts = self._get_filtered_alerts(alerts, search, severity_filter)

        if not filtered_alerts:
            st.warning("No alerts match filters")
            return {"alert_id": None, "action": None}

        # Transform and render
        table_data = self.transformer.transform(filtered_alerts)
        self.table_renderer.render_table(table_data)

        if not show_actions:
            return {"alert_id": None, "action": None}

        # Actions
        st.divider()

        col1, col2, col3 = st.columns(3)

        alert_names = [a.get('alert_name', '—') for a in filtered_alerts]
        alert_id = st.selectbox(
            "Select Alert",
            options=alert_names,
            key=self._get_key("select"),
        )

        with col1:
            if st.button("✅ Acknowledge", key=self._get_key("acknowledge")):
                return {"alert_id": alert_id, "action": "acknowledge"}

        with col2:
            if st.button("✔️ Resolve", key=self._get_key("resolve")):
                return {"alert_id": alert_id, "action": "resolve"}

        with col3:
            if st.button("🔇 Suppress", key=self._get_key("suppress")):
                return {"alert_id": alert_id, "action": "suppress"}

        return {"alert_id": alert_id, "action": None}

    def render_detailed(self, alert: Dict[str, Any]) -> None:
        """Render detailed view of alert."""
        self.detail_renderer.render_detail(alert)

    @staticmethod
    def _get_filtered_alerts(
        alerts: List[Dict[str, Any]],
        search: str = "",
        severity_filter: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Filter alerts based on criteria."""
        if severity_filter is None:
            severity_filter = []

        return [
            a
            for a in alerts
            if (not search or search.lower() in a.get('alert_name', '').lower())
            and (not severity_filter or a.get('severity', '') in severity_filter)
        ]


class AnomalyTable(BaseComponent):
    """Display anomalies - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "anomaly_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or AnomalyTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AnomalyDetailRenderer()

    def render(
        self,
        anomalies: List[Dict[str, Any]],
        show_actions: bool = True,
    ) -> Dict[str, Any]:
        """Render anomalies table."""
        if not anomalies:
            st.info("No anomalies found")
            return {"anomaly_id": None, "action": None}

        col1, col2 = st.columns([2, 2])

        with col1:
            search = st.text_input(
                "Search anomalies",
                placeholder="Filter by type...",
                key=self._get_key("search"),
            )

        with col2:
            severity_filter = st.multiselect(
                "Severity",
                options=["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"],
                default=["CRITICAL", "HIGH"],
                key=self._get_key("severity"),
            )

        # Filter anomalies
        filtered_anomalies = self._get_filtered_anomalies(anomalies, search, severity_filter)

        if not filtered_anomalies:
            st.warning("No anomalies match filters")
            return {"anomaly_id": None, "action": None}

        # Transform and render
        table_data = self.transformer.transform(filtered_anomalies)
        self.table_renderer.render_table(table_data)

        if not show_actions:
            return {"anomaly_id": None, "action": None}

        # Actions
        st.divider()

        col1, col2 = st.columns(2)

        anomaly_types = [a.get('anomaly_type', '—') for a in filtered_anomalies]
        anomaly_id = st.selectbox(
            "Select Anomaly",
            options=anomaly_types,
            key=self._get_key("select"),
        )

        with col1:
            investigation_notes = st.text_area(
                "Investigation Notes",
                key=self._get_key("notes"),
            )

        with col2:
            if st.button("🔍 Mark Investigated", key=self._get_key("investigate")):
                return {
                    "anomaly_id": anomaly_id,
                    "action": "investigate",
                    "notes": investigation_notes,
                }

        return {
            "anomaly_id": anomaly_id,
            "action": None,
        }

    def render_detailed(self, anomaly: Dict[str, Any]) -> None:
        """Render detailed view of anomaly."""
        self.detail_renderer.render_detail(anomaly)

    @staticmethod
    def _get_filtered_anomalies(
        anomalies: List[Dict[str, Any]],
        search: str = "",
        severity_filter: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Filter anomalies based on criteria."""
        if severity_filter is None:
            severity_filter = []

        return [
            a
            for a in anomalies
            if (not search or search.lower() in a.get('anomaly_type', '').lower())
            and (not severity_filter or a.get('severity', '') in severity_filter)
        ]


class HealthScoreCard(BaseComponent):
    """Card component for displaying health score - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "health_score",
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.detail_renderer = detail_renderer or HealthScoreDetailRenderer()

    def render(
        self,
        health_score: float,
        health_status: str,
        critical_issues: Dict[str, Any],
    ) -> None:
        """Render health score card."""
        health_data = {
            "health_score": health_score,
            "health_status": health_status,
            "critical_issues": critical_issues,
        }
        self.detail_renderer.render_detail(health_data)

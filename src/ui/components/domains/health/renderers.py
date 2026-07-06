"""Health checks rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List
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


class MetricsRenderer(ABC):
    """Abstract renderer for metrics."""

    @abstractmethod
    def render_metrics(self, **kwargs) -> None:
        """Render metrics display."""
        pass


class HealthMetricsRenderer(MetricsRenderer):
    """Render health score metrics."""

    def render_metrics(
        self,
        health_score: float = 0.0,
        total_violations: int = 0,
        critical_count: int = 0,
        high_count: int = 0,
        medium_count: int = 0,
    ) -> None:
        """Render health score summary metrics."""
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric(
                "Health Score",
                f"{health_score:.0f}%",
                help="Overall governance health",
            )

        with col2:
            st.metric(
                "Total Violations",
                total_violations,
                help="All severity levels",
            )

        with col3:
            st.metric(
                "Critical",
                critical_count,
                help="Require immediate action",
            )

        with col4:
            st.metric(
                "High",
                high_count,
                help="Should address soon",
            )

        with col5:
            st.metric(
                "Medium",
                medium_count,
                help="Review and plan remediation",
            )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Dict[str, Any]) -> None:
        """Render detail view for an item."""
        pass


class HealthScanDetailRenderer(DetailRenderer):
    """Render health scan detail views."""

    def render_detail(self, scan: Dict[str, Any]) -> None:
        """Render health scan details."""
        st.subheader(f"🔍 {scan.get('scan_type', 'Health Scan')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Status", scan.get("status", "UNKNOWN"))
        with col2:
            st.metric("Findings", scan.get("findings_count", 0))
        with col3:
            st.metric("Max Severity", scan.get("max_severity", "N/A"))

        if scan.get("description"):
            st.markdown(f"**Description:** {scan.get('description')}")

        if scan.get("timestamp"):
            st.markdown(f"**Timestamp:** {scan.get('timestamp')}")


class ViolationDetailRenderer(DetailRenderer):
    """Render violation detail views."""

    def render_detail(self, violation: Dict[str, Any]) -> None:
        """Render violation details."""
        st.subheader(f"⚠️ {violation.get('violation_type', 'Violation')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Severity", violation.get("severity", "UNKNOWN"))
        with col2:
            st.metric("Entity", violation.get("details", {}).get("entity_name", "N/A"))
        with col3:
            st.metric("Type", violation.get("violation_type", "UNKNOWN"))

        if violation.get("description"):
            st.markdown(f"**Issue:** {violation.get('description')}")

        if violation.get("remediation"):
            st.markdown(f"**Remediation:** {violation.get('remediation')}")

        if violation.get("details"):
            st.markdown("**Details:**")
            st.json(violation.get("details"))

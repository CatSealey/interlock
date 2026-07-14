"""Health checks result and violation table components (SOLID-compliant refactor)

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

from typing import Optional, List, Dict, Any
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.health.transformers import (
    TableDataTransformer,
    HealthScanTransformer,
    ViolationTransformer,
    InactivityViolationTransformer,
    PrivilegeViolationTransformer,
    NetworkViolationTransformer,
    ResourceViolationTransformer,
)
from src.ui.components.domains.health.renderers import (
    TableRenderer,
    MetricsRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    HealthMetricsRenderer,
    HealthScanDetailRenderer,
    ViolationDetailRenderer,
)


class HealthScanResultsTable(BaseComponent):
    """Display health scan results - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "health_scan_results",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        metrics_renderer: Optional[MetricsRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or HealthScanTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.metrics_renderer = metrics_renderer or HealthMetricsRenderer()
        self.detail_renderer = detail_renderer or HealthScanDetailRenderer()

    def render(self, results: Optional[List[Dict[str, Any]]] = None, title: str = "Health Scan Results") -> None:
        """Render health scan results table."""
        if not results:
            st.info("No results available")
            return

        st.subheader(title)

        table_data = self.transformer.transform(results)
        self.table_renderer.render_table(table_data)

    def render_summary(
        self,
        health_score: float = 0.0,
        total_violations: int = 0,
        critical_count: int = 0,
        high_count: int = 0,
        medium_count: int = 0,
    ) -> None:
        """Render health score summary metrics."""
        self.metrics_renderer.render_metrics(
            health_score=health_score,
            total_violations=total_violations,
            critical_count=critical_count,
            high_count=high_count,
            medium_count=medium_count,
        )

    def render_detailed(self, scan: Dict[str, Any]) -> None:
        """Render detailed view of health scan."""
        self.detail_renderer.render_detail(scan)


class ViolationTable(BaseComponent):
    """Display violations - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "violation_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or ViolationTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or ViolationDetailRenderer()

    def render(self, violations: Optional[List[Dict[str, Any]]] = None, title: str = "Violations") -> None:
        """Render violations table."""
        if not violations:
            st.info("No violations found")
            return

        st.subheader(title)

        table_data = self.transformer.transform(violations)
        self.table_renderer.render_table(table_data)

    def render_severity_filtered(self, violations: Optional[List[Dict[str, Any]]] = None, severity: str = "") -> None:
        """Render violations filtered by severity."""
        if not violations:
            st.info(f"No {severity} violations found")
            return

        filtered = [v for v in violations if v.get("severity") == severity]

        if not filtered:
            st.info(f"No {severity} violations found")
            return

        st.subheader(f"{severity} Violations")

        table_data = self.transformer.transform(filtered)
        self.table_renderer.render_table(table_data)

    def render_inactivity_violations(self, violations: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render inactivity/dormancy violations."""
        if not violations:
            st.info("No inactivity violations found")
            return

        st.subheader("Inactivity & Dormancy Violations")

        transformer = InactivityViolationTransformer()
        table_data = transformer.transform(violations)
        self.table_renderer.render_table(table_data)

    def render_privilege_violations(self, violations: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render privilege distribution violations."""
        if not violations:
            st.info("No privilege violations found")
            return

        st.subheader("Privilege Distribution Violations")

        transformer = PrivilegeViolationTransformer()
        table_data = transformer.transform(violations)
        self.table_renderer.render_table(table_data)

    def render_network_violations(self, violations: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render network perimeter violations."""
        if not violations:
            st.info("No network violations found")
            return

        st.subheader("Network & Data Share Violations")

        transformer = NetworkViolationTransformer()
        table_data = transformer.transform(violations)
        self.table_renderer.render_table(table_data)

    def render_resource_violations(self, violations: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render resource efficiency violations."""
        if not violations:
            st.info("No resource violations found")
            return

        st.subheader("Resource Efficiency Violations")

        transformer = ResourceViolationTransformer()
        table_data = transformer.transform(violations)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, violation: Dict[str, Any]) -> None:
        """Render detailed view of violation."""
        self.detail_renderer.render_detail(violation)

"""Authentication/Network Security table display components (SOLID-compliant refactor)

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

from typing import Optional, Any, List, Dict
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.auth.transformers import (
    TableDataTransformer,
    NetworkPolicyTransformer,
    AuthenticationPolicyTransformer,
    ComplianceRuleTransformer,
)
from src.ui.components.domains.auth.renderers import (
    TableRenderer,
    DetailRenderer,
    DashboardRenderer,
    StreamlitTableRenderer,
    NetworkPolicyDetailRenderer,
    AuthenticationPolicyDetailRenderer,
    ComplianceValidationRenderer,
    ComplianceDashboardRenderer,
)
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    ComplianceValidationDTO,
)


class NetworkPolicyTable(BaseComponent):
    """Display network security policies - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "network_policy_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or NetworkPolicyTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or NetworkPolicyDetailRenderer()

    def render(self, policies: Optional[List[NetworkPolicyDTO]] = None) -> None:
        """Render table of network policies."""
        if not policies:
            import streamlit as st
            st.info("No network policies configured yet")
            return

        table_data = self.transformer.transform(policies)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, policy: NetworkPolicyDTO) -> None:
        """Render detailed view of network policy."""
        self.detail_renderer.render_detail(policy)


class AuthenticationPolicyTable(BaseComponent):
    """Display authentication policies - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "auth_policy_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.transformer = transformer or AuthenticationPolicyTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AuthenticationPolicyDetailRenderer()

    def render(self, policies: Optional[List[AuthenticationPolicyDTO]] = None) -> None:
        """Render table of authentication policies."""
        if not policies:
            import streamlit as st
            st.info("No authentication policies configured yet")
            return

        table_data = self.transformer.transform(policies)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, policy: AuthenticationPolicyDTO) -> None:
        """Render detailed view of authentication policy."""
        self.detail_renderer.render_detail(policy)


class ComplianceRulesTable(BaseComponent):
    """Display compliance rules - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "compliance_rules_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.transformer = transformer or ComplianceRuleTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()

    def render(self, rules: Optional[List[ComplianceRuleDTO]] = None) -> None:
        """Render table of compliance rules."""
        if not rules:
            import streamlit as st
            st.info("No compliance rules defined for this framework")
            return

        table_data = self.transformer.transform(rules)
        self.table_renderer.render_table(table_data)


class ComplianceValidationResultsTable(BaseComponent):
    """Display compliance validation results - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "compliance_results_table",
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.detail_renderer = detail_renderer or ComplianceValidationRenderer()

    def render(self, validation: Optional[ComplianceValidationDTO] = None) -> None:
        """Render compliance validation results."""
        if validation:
            self.detail_renderer.render_detail(validation)


class ComplianceDashboard(BaseComponent):
    """Display compliance dashboard - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "compliance_dashboard",
        table_renderer: Optional[TableRenderer] = None,
        dashboard_renderer: Optional[DashboardRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.dashboard_renderer = dashboard_renderer or ComplianceDashboardRenderer(
            self.table_renderer
        )

    def render(
        self,
        frameworks: Optional[List[str]] = None,
        compliance_scores: Optional[Dict[str, float]] = None,
        non_compliant_count: int = 0,
    ) -> None:
        """Render compliance dashboard."""
        if frameworks and compliance_scores is not None:
            self.dashboard_renderer.render_dashboard(
                frameworks=frameworks,
                compliance_scores=compliance_scores,
                non_compliant_count=non_compliant_count,
            )

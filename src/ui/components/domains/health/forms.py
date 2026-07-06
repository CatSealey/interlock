"""Health checks scan configuration form components (SOLID-compliant refactor)

Architecture:
- FormRenderers: Encapsulate form field rendering (SRP)
- Forms: Orchestrate renderers using dependency injection (DIP)
- Components: Consistent interface for all forms (LSP)
"""

from typing import Optional, Dict, Any
import streamlit as st
from src.ui.components.core.base import BaseForm


class ScanConfigurationFormRenderer:
    """Render scan configuration form fields."""

    def render_dormancy_config(self, key_prefix: str) -> Dict[str, Any]:
        """Render dormancy scan configuration."""
        col1, col2 = st.columns(2)

        with col1:
            inactive_days = st.slider(
                "Inactive User Threshold (days)",
                min_value=30,
                max_value=365,
                value=90,
                help="Users not logging in for this many days",
                key=f"{key_prefix}_inactive_days",
            )

        with col2:
            dormant_days = st.slider(
                "Dormant Role Threshold (days)",
                min_value=30,
                max_value=365,
                value=180,
                help="Roles with no query execution for this many days",
                key=f"{key_prefix}_dormant_days",
            )

        return {
            "inactive_days": inactive_days,
            "dormant_days": dormant_days,
        }

    def render_privilege_config(self, key_prefix: str) -> Dict[str, Any]:
        """Render privilege scan configuration."""
        accountadmin_limit = st.slider(
            "ACCOUNTADMIN User Limit",
            min_value=2,
            max_value=10,
            value=4,
            help="Maximum human accounts with ACCOUNTADMIN role",
            key=f"{key_prefix}_accountadmin_limit",
        )

        return {
            "accountadmin_limit": accountadmin_limit,
        }

    def render_network_config(self) -> Dict[str, Any]:
        """Render network perimeter configuration."""
        st.info("Network perimeter scan will check:")
        st.markdown("- Network policy CIDR restrictions")
        st.markdown("- Active data shares and external access")
        st.markdown("- Managed accounts linkage")

        return {}

    def render_resource_config(self) -> Dict[str, Any]:
        """Render resource auditor configuration."""
        st.info("Resource auditor will check:")
        st.markdown("- Warehouse sizing and efficiency")
        st.markdown("- Auto-suspend configurations")
        st.markdown("- Cost optimization opportunities")

        return {}

    def render_form(self, key_prefix: str) -> Optional[Dict[str, Any]]:
        """Render complete scan configuration form."""
        st.subheader("Scan Configuration")

        scan_name = st.text_input(
            "Scan Name",
            placeholder="Daily Health Check",
            key=f"{key_prefix}_name",
        )

        scan_type = st.selectbox(
            "Scan Type",
            options=[
                "DORMANCY_SWEEPER",
                "PRIVILEGE_FOOTPRINT",
                "FUTURE_GRANTS",
                "NETWORK_PERIMETER",
                "RESOURCE_AUDITOR",
            ],
            key=f"{key_prefix}_type",
        )

        description = st.text_area(
            "Description",
            placeholder="Optional scan description",
            key=f"{key_prefix}_description",
        )

        st.divider()

        # Render type-specific configuration
        config = {}
        if scan_type == "DORMANCY_SWEEPER":
            config = self.render_dormancy_config(key_prefix)
        elif scan_type == "PRIVILEGE_FOOTPRINT":
            config = self.render_privilege_config(key_prefix)
        elif scan_type == "NETWORK_PERIMETER":
            config = self.render_network_config()
        elif scan_type == "RESOURCE_AUDITOR":
            config = self.render_resource_config()

        return {
            "scan_name": scan_name,
            "scan_type": scan_type,
            "description": description,
            **config,
        }


class ScanConfigurationForm(BaseForm):
    """Configure health scans - dependency injection pattern (DIP)."""

    def __init__(self, key_prefix: str = "scan_config", renderer: Optional[ScanConfigurationFormRenderer] = None):
        super().__init__(key_prefix)
        self.renderer: ScanConfigurationFormRenderer = renderer or ScanConfigurationFormRenderer()

    def _render_fields(self) -> Optional[Dict[str, Any]]:
        """Render form fields for scan configuration."""
        return self.renderer.render_form(self.key_prefix)

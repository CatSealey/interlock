"""Auth rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Union, Optional, Literal
import streamlit as st
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceValidationDTO,
)


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.width: Literal["stretch", "content"] = "stretch" if use_container_width else "content"

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width=self.width,
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Union[NetworkPolicyDTO, AuthenticationPolicyDTO, ComplianceValidationDTO]) -> None:
        """Render detail view for an item."""
        pass


class NetworkPolicyDetailRenderer(DetailRenderer):
    """Render network policy detail views."""

    def render_detail(self, item: Union[NetworkPolicyDTO, AuthenticationPolicyDTO, ComplianceValidationDTO]) -> None:
        """Render network policy details."""
        if not isinstance(item, NetworkPolicyDTO):
            return

        st.subheader(f"🔒 {item.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Policy Type", item.policy_type)
        with col2:
            st.metric("Status", "Active" if item.is_enabled else "Inactive")
        with col3:
            st.metric("Created By", item.created_by or "System")

        if item.description:
            st.markdown(f"**Description:** {item.description}")


class AuthenticationPolicyDetailRenderer(DetailRenderer):
    """Render authentication policy detail views."""

    def render_detail(self, item: Union[NetworkPolicyDTO, AuthenticationPolicyDTO, ComplianceValidationDTO]) -> None:
        """Render authentication policy details."""
        if not isinstance(item, AuthenticationPolicyDTO):
            return

        st.subheader(f"🔐 {item.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("MFA Required", "Yes" if item.requires_mfa else "No")
        with col2:
            st.metric("SSO Required", "Yes" if item.requires_sso else "No")
        with col3:
            st.metric("IP Restricted", "Yes" if item.ip_restricted else "No")

        if item.description:
            st.markdown(f"**Description:** {item.description}")


class DashboardRenderer(ABC):
    """Abstract renderer for dashboards."""

    @abstractmethod
    def render_dashboard(self, frameworks: List[str], compliance_scores: Dict[str, float], non_compliant_count: int) -> None:
        """Render dashboard view."""
        pass


class ComplianceValidationRenderer(DetailRenderer):
    """Render compliance validation results."""

    def render_detail(self, item: Union[NetworkPolicyDTO, AuthenticationPolicyDTO, ComplianceValidationDTO]) -> None:
        """Render compliance validation details."""
        if isinstance(item, ComplianceValidationDTO):
            st.subheader("✅ Compliance Validation")
            st.metric("Compliance Score", f"{item.compliance_score:.1f}%")
            st.metric("Framework", item.framework)
            st.metric("Status", "Compliant" if item.is_compliant else "Non-Compliant")
            if item.failed_rules:
                st.warning(f"Failed Rules: {len(item.failed_rules)}")
            if item.passed_rules:
                st.success(f"Passed Rules: {len(item.passed_rules)}")


class ComplianceDashboardRenderer(DashboardRenderer):
    """Render compliance dashboard."""

    def __init__(self, table_renderer: TableRenderer) -> None:
        self.table_renderer = table_renderer

    def render_dashboard(self, frameworks: List[str], compliance_scores: Dict[str, float], non_compliant_count: int) -> None:
        """Render compliance dashboard."""
        st.subheader("📊 Compliance Dashboard")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Frameworks", len(frameworks))
        with col2:
            st.metric("Average Score", f"{sum(compliance_scores.values()) / len(compliance_scores):.1f}%" if compliance_scores else "0%")
        with col3:
            st.metric("Non-Compliant", non_compliant_count)

        if compliance_scores:
            st.bar_chart(compliance_scores)

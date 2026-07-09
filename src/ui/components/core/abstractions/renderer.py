"""Rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Union, Literal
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

    def __init__(self, use_container_width: bool = True):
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
    def render_detail(self, item: Any) -> None:
        """Render detail view for an item."""
        pass


class NetworkPolicyDetailRenderer(DetailRenderer):
    """Render network policy detail views."""

    def render_detail(self, item: NetworkPolicyDTO) -> None:
        """Render network policy details."""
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

        if item.ip_whitelist_entries:
            st.subheader("IP Whitelist Entries")
            for entry in item.ip_whitelist_entries:
                st.code(entry)

        if item.vpc_rules:
            st.subheader("VPC Rules")
            for rule in item.vpc_rules:
                st.code(rule)


class AuthenticationPolicyDetailRenderer(DetailRenderer):
    """Render authentication policy detail views."""

    def render_detail(self, item: AuthenticationPolicyDTO) -> None:
        """Render authentication policy details."""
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

        st.subheader("Allowed Authentication Methods")
        col1, col2, col3, col4 = st.columns(4)
        methods = item.allowed_auth_methods or []

        with col1:
            st.info(f"{'✅' if 'PASSWORD' in methods else '❌'} Password")
        with col2:
            st.info(f"{'✅' if 'MFA' in methods else '❌'} MFA")
        with col3:
            st.info(f"{'✅' if 'SSO' in methods else '❌'} SSO")
        with col4:
            st.info(f"{'✅' if 'OAUTH' in methods else '❌'} OAuth")


class ComplianceValidationRenderer(DetailRenderer):
    """Render compliance validation results."""

    def render_detail(self, item: ComplianceValidationDTO) -> None:
        """Render compliance validation results."""
        st.subheader(f"Compliance Validation Results - {item.framework}")

        col1, col2, col3 = st.columns(3)

        with col1:
            status_text = "✅ Compliant" if item.is_compliant else "⚠️ Non-Compliant"
            st.metric("Status", status_text)

        with col2:
            st.metric("Compliance Score", f"{item.compliance_score:.1f}%")

        with col3:
            st.metric(
                "Rules Status",
                f"{len(item.passed_rules)}/{len(item.passed_rules) + len(item.failed_rules)}"
            )

        if item.passed_rules:
            st.success(f"✅ **Passed Rules ({len(item.passed_rules)})**")
            for rule_id in item.passed_rules:
                st.code(rule_id)

        if item.failed_rules:
            st.error(f"❌ **Failed Rules ({len(item.failed_rules)})**")
            for rule_id in item.failed_rules:
                st.code(rule_id)

        if item.remediation_required:
            st.warning(f"⚠️ **Remediation Required ({len(item.remediation_required)})**")
            for step in item.remediation_required:
                st.code(step)


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Dict[str, Union[str, bool, None]]:
        """Render form and return submitted data."""
        pass


class DashboardRenderer(ABC):
    """Abstract renderer for dashboard views."""

    @abstractmethod
    def render_dashboard(self, **kwargs) -> None:
        """Render dashboard."""
        pass


class ComplianceDashboardRenderer(DashboardRenderer):
    """Render compliance dashboard."""

    def __init__(self, table_renderer: TableRenderer):
        self.table_renderer = table_renderer

    def render_dashboard(self, **kwargs) -> None:
        """Render compliance dashboard."""
        frameworks: List[str] = kwargs.get("frameworks", [])
        compliance_scores: Dict[str, float] = kwargs.get("compliance_scores", {})
        non_compliant_count: int = kwargs.get("non_compliant_count", 0)

        st.subheader("Compliance Overview")

        col1, col2, col3, col4 = st.columns(4)

        frameworks_count = len(frameworks)
        avg_score = (
            sum(compliance_scores.values()) / len(compliance_scores)
            if compliance_scores
            else 0
        )

        with col1:
            st.metric("Frameworks Configured", frameworks_count)
        with col2:
            st.metric("Average Compliance Score", f"{avg_score:.1f}%")
        with col3:
            st.metric("Non-Compliant Policies", non_compliant_count)
        with col4:
            compliant_count = len([s for s in compliance_scores.values() if s >= 90])
            st.metric("Fully Compliant", compliant_count)

        if compliance_scores:
            st.subheader("Compliance Scores by Framework")
            scores_data = [
                {"Framework": fw, "Score": score}
                for fw, score in compliance_scores.items()
            ]
            self.table_renderer.render_table(scores_data)

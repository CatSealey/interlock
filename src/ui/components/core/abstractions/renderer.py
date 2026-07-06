"""Rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Dict, List, TypeVar, Union
import streamlit as st
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceValidationDTO,
)

T = TypeVar('T')


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True):
        self.use_container_width = use_container_width

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width='stretch' if self.use_container_width else 'content',
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: T) -> None:
        """Render detail view for an item."""
        pass


class NetworkPolicyDetailRenderer(DetailRenderer):
    """Render network policy detail views."""

    def render_detail(self, policy: NetworkPolicyDTO) -> None:
        """Render network policy details."""
        st.subheader(f"🔒 {policy.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Policy Type", policy.policy_type)
        with col2:
            st.metric("Status", "Active" if policy.is_enabled else "Inactive")
        with col3:
            st.metric("Created By", policy.created_by or "System")

        if policy.description:
            st.markdown(f"**Description:** {policy.description}")

        if policy.ip_whitelist_entries:
            st.subheader("IP Whitelist Entries")
            for entry in policy.ip_whitelist_entries:
                st.code(entry)

        if policy.vpc_rules:
            st.subheader("VPC Rules")
            for rule in policy.vpc_rules:
                st.code(rule)


class AuthenticationPolicyDetailRenderer(DetailRenderer):
    """Render authentication policy detail views."""

    def render_detail(self, policy: AuthenticationPolicyDTO) -> None:
        """Render authentication policy details."""
        st.subheader(f"🔐 {policy.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("MFA Required", "Yes" if policy.requires_mfa else "No")
        with col2:
            st.metric("SSO Required", "Yes" if policy.requires_sso else "No")
        with col3:
            st.metric("IP Restricted", "Yes" if policy.ip_restricted else "No")

        if policy.description:
            st.markdown(f"**Description:** {policy.description}")

        st.subheader("Allowed Authentication Methods")
        col1, col2, col3, col4 = st.columns(4)
        methods = policy.allowed_auth_methods or []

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

    def render_detail(self, validation: ComplianceValidationDTO) -> None:
        """Render compliance validation results."""
        st.subheader(f"Compliance Validation Results - {validation.framework}")

        col1, col2, col3 = st.columns(3)

        with col1:
            status_text = "✅ Compliant" if validation.is_compliant else "⚠️ Non-Compliant"
            st.metric("Status", status_text)

        with col2:
            st.metric("Compliance Score", f"{validation.compliance_score:.1f}%")

        with col3:
            st.metric(
                "Rules Status",
                f"{len(validation.passed_rules)}/{len(validation.passed_rules) + len(validation.failed_rules)}"
            )

        if validation.passed_rules:
            st.success(f"✅ **Passed Rules ({len(validation.passed_rules)})**")
            for rule_id in validation.passed_rules:
                st.code(rule_id)

        if validation.failed_rules:
            st.error(f"❌ **Failed Rules ({len(validation.failed_rules)})**")
            for rule_id in validation.failed_rules:
                st.code(rule_id)

        if validation.remediation_required:
            st.warning(f"⚠️ **Remediation Required ({len(validation.remediation_required)})**")
            for step in validation.remediation_required:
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

    def render_dashboard(
        self,
        frameworks: List[str],
        compliance_scores: Dict[str, float],
        non_compliant_count: int,
    ) -> None:
        """Render compliance dashboard."""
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

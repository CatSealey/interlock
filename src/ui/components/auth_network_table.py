"""Authentication/Network Security table display components"""

from typing import List, Optional
import streamlit as st
from src.ui.components.base import BaseComponent
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    ComplianceValidationDTO,
)


class NetworkPolicyTable(BaseComponent):
    """Display table of network security policies"""

    def __init__(self, key_prefix: str = "network_policy_table"):
        super().__init__(key_prefix)

    def render(self, policies: List[NetworkPolicyDTO]) -> None:
        """Render network policies table"""
        if not policies:
            st.info("No network policies configured yet")
            return

        # Prepare data for table
        table_data = []
        for policy in policies:
            table_data.append({
                "🔒 Policy ID": policy.policy_id,
                "📋 Name": policy.policy_name,
                "🎯 Type": policy.policy_type,
                "✅ Enabled": "Yes" if policy.is_enabled else "No",
                "📝 Description": policy.description or "—",
                "👤 Created By": policy.created_by or "—",
            })

        st.dataframe(
            data=table_data,
            use_container_width=True,
            hide_index=True,
            key=self._get_key("dataframe"),
        )

    def render_detailed(self, policy: NetworkPolicyDTO) -> None:
        """Render detailed view of a single network policy"""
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


class AuthenticationPolicyTable(BaseComponent):
    """Display table of authentication policies"""

    def __init__(self, key_prefix: str = "auth_policy_table"):
        super().__init__(key_prefix)

    def render(self, policies: List[AuthenticationPolicyDTO]) -> None:
        """Render authentication policies table"""
        if not policies:
            st.info("No authentication policies configured yet")
            return

        # Prepare data for table
        table_data = []
        for policy in policies:
            auth_methods = ", ".join(policy.allowed_auth_methods or [])
            table_data.append({
                "🔐 Policy ID": policy.policy_id,
                "📋 Name": policy.policy_name,
                "✅ Enabled": "Yes" if policy.is_enabled else "No",
                "🔒 MFA Required": "Yes" if policy.requires_mfa else "No",
                "🌐 SSO Required": "Yes" if policy.requires_sso else "No",
                "🗺️ IP Restricted": "Yes" if policy.ip_restricted else "No",
                "📝 Methods": auth_methods,
                "👤 Created By": policy.created_by or "—",
            })

        st.dataframe(
            data=table_data,
            use_container_width=True,
            hide_index=True,
            key=self._get_key("dataframe"),
        )

    def render_detailed(self, policy: AuthenticationPolicyDTO) -> None:
        """Render detailed view of a single authentication policy"""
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


class ComplianceRulesTable(BaseComponent):
    """Display table of compliance rules"""

    def __init__(self, key_prefix: str = "compliance_rules_table"):
        super().__init__(key_prefix)

    def render(self, rules: List[ComplianceRuleDTO]) -> None:
        """Render compliance rules table"""
        if not rules:
            st.info("No compliance rules defined for this framework")
            return

        # Prepare data for table
        table_data = []
        for rule in rules:
            table_data.append({
                "📋 Rule ID": rule.rule_id,
                "📝 Name": rule.rule_name,
                "🎯 Severity": rule.severity,
                "✅ Mandatory": "Yes" if rule.is_mandatory else "No",
                "📖 Description": rule.description or "—",
            })

        st.dataframe(
            data=table_data,
            use_container_width=True,
            hide_index=True,
            key=self._get_key("dataframe"),
        )


class ComplianceValidationResultsTable(BaseComponent):
    """Display compliance validation results"""

    def __init__(self, key_prefix: str = "compliance_results_table"):
        super().__init__(key_prefix)

    def render(self, validation: ComplianceValidationDTO) -> None:
        """Render compliance validation results"""
        st.subheader(f"Compliance Validation Results - {validation.framework}")

        # Score and status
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

        # Passed rules
        if validation.passed_rules:
            st.success(f"✅ **Passed Rules ({len(validation.passed_rules)})**")
            for rule_id in validation.passed_rules:
                st.code(rule_id)

        # Failed rules
        if validation.failed_rules:
            st.error(f"❌ **Failed Rules ({len(validation.failed_rules)})**")
            for rule_id in validation.failed_rules:
                st.code(rule_id)

        # Remediation required
        if validation.remediation_required:
            st.warning(f"⚠️ **Remediation Required ({len(validation.remediation_required)})**")
            for step in validation.remediation_required:
                st.code(step)


class ComplianceDashboard(BaseComponent):
    """Display compliance dashboard with summary metrics"""

    def __init__(self, key_prefix: str = "compliance_dashboard"):
        super().__init__(key_prefix)

    def render(
        self,
        frameworks: List[str],
        compliance_scores: dict,
        non_compliant_count: int,
    ) -> None:
        """Render compliance dashboard"""
        st.subheader("Compliance Overview")

        # Metrics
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

        # Per-framework scores
        if compliance_scores:
            st.subheader("Compliance Scores by Framework")
            scores_data = [
                {"Framework": fw, "Score": score}
                for fw, score in compliance_scores.items()
            ]
            st.dataframe(
                data=scores_data,
                use_container_width=True,
                hide_index=True,
            )

"""Authentication/Network Security form components"""

from typing import Any, Optional, Tuple
import streamlit as st
from src.ui.components.core.base import BaseForm
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
)


class NetworkPolicyForm(BaseForm):
    """Reusable form for creating network security policies"""

    def __init__(self, key_prefix: str = "network_policy_form"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[NetworkPolicyDTO]:
        """Render form fields for network policy creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Policy Details")

            policy_name = st.text_input(
                "Policy Name",
                placeholder="Production IP Whitelist",
                help="Descriptive name for the network policy",
                key=self._get_key("name"),
            )

            policy_type = st.selectbox(
                "Policy Type",
                options=["IP_WHITELIST", "VPC_RULES", "PERIMETER"],
                help="Type of network security policy",
                key=self._get_key("type"),
            )

            description = st.text_area(
                "Description",
                placeholder="Policy description and purpose...",
                help="Business context and rationale",
                key=self._get_key("description"),
                height=100,
            )

        with col2:
            st.subheader("Configuration")

            if policy_type == "IP_WHITELIST":
                ip_entries = st.text_area(
                    "IP Whitelist Entries (one per line)",
                    placeholder="10.0.0.0/8\n192.168.1.0/24",
                    help="IP addresses or CIDR notation",
                    key=self._get_key("ip_entries"),
                    height=120,
                )
                ip_list = [ip.strip() for ip in ip_entries.split('\n') if ip.strip()]
            else:
                ip_list = []

            if policy_type == "VPC_RULES":
                vpc_rules = st.text_area(
                    "VPC Rules (one per line)",
                    placeholder="vpc-12345\nvpc-67890",
                    help="VPC IDs or rules",
                    key=self._get_key("vpc_rules"),
                    height=120,
                )
                vpc_list = [vpc.strip() for vpc in vpc_rules.split('\n') if vpc.strip()]
            else:
                vpc_list = []

            is_enabled = st.checkbox(
                "✅ Enable Policy",
                value=True,
                key=self._get_key("enabled"),
            )

        # Validation
        if not policy_name or not policy_type:
            st.warning("Policy name and type are required")
            return None

        return NetworkPolicyDTO(
            policy_id=f"netpol_{policy_name.lower().replace(' ', '_')}",
            policy_name=policy_name,
            policy_type=policy_type,
            description=description if description else None,
            ip_whitelist_entries=ip_list,
            vpc_rules=vpc_list,
            is_enabled=is_enabled,
        )


class AuthenticationPolicyForm(BaseForm):
    """Reusable form for creating authentication policies"""

    def __init__(self, key_prefix: str = "auth_policy_form"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[AuthenticationPolicyDTO]:
        """Render form fields for authentication policy creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Policy Details")

            policy_name = st.text_input(
                "Policy Name",
                placeholder="High Security Authentication",
                help="Descriptive name for the auth policy",
                key=self._get_key("name"),
            )

            description = st.text_area(
                "Description",
                placeholder="Policy description and rationale...",
                help="Business context and security objectives",
                key=self._get_key("description"),
                height=100,
            )

        with col2:
            st.subheader("Authentication Requirements")

            requires_mfa = st.checkbox(
                "🔐 Require Multi-Factor Authentication",
                value=False,
                key=self._get_key("mfa"),
            )

            requires_sso = st.checkbox(
                "🌐 Require Single Sign-On",
                value=False,
                key=self._get_key("sso"),
            )

            ip_restricted = st.checkbox(
                "🗺️ IP Restricted",
                value=False,
                key=self._get_key("ip_restricted"),
            )

        # Authentication methods
        st.subheader("Allowed Authentication Methods")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            allow_password = st.checkbox(
                "Password",
                value=True,
                key=self._get_key("method_password"),
            )

        with col2:
            allow_mfa_opt = st.checkbox(
                "MFA",
                value=requires_mfa,
                key=self._get_key("method_mfa"),
            )

        with col3:
            allow_sso_opt = st.checkbox(
                "SSO",
                value=requires_sso,
                key=self._get_key("method_sso"),
            )

        with col4:
            allow_oauth = st.checkbox(
                "OAuth",
                value=False,
                key=self._get_key("method_oauth"),
            )

        allowed_methods = []
        if allow_password:
            allowed_methods.append("PASSWORD")
        if allow_mfa_opt:
            allowed_methods.append("MFA")
        if allow_sso_opt:
            allowed_methods.append("SSO")
        if allow_oauth:
            allowed_methods.append("OAUTH")

        # Validation
        if not policy_name:
            st.warning("Policy name is required")
            return None

        if not allowed_methods:
            st.warning("At least one authentication method must be selected")
            return None

        return AuthenticationPolicyDTO(
            policy_id=f"authpol_{policy_name.lower().replace(' ', '_')}",
            policy_name=policy_name,
            description=description if description else None,
            requires_mfa=requires_mfa,
            requires_sso=requires_sso,
            ip_restricted=ip_restricted,
            allowed_auth_methods=allowed_methods,
        )


class ComplianceConfigurationForm(BaseForm):
    """Form for configuring compliance validation"""

    def __init__(self, key_prefix: str = "compliance_config_form"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[Tuple[str, list]]:
        """Render form fields for compliance configuration"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Compliance Framework")

            framework = st.selectbox(
                "Select Framework",
                options=["SOC2", "HIPAA", "PCI_DSS", "GDPR", "INTERNAL"],
                help="Compliance framework to validate against",
                key=self._get_key("framework"),
            )

        with col2:
            st.subheader("Policies to Validate")

            # In a real app, this would load actual policies
            policies_text = st.text_area(
                "Select Policies (one per line)",
                placeholder="policy_id_1\npolicy_id_2",
                help="IDs of policies to validate",
                key=self._get_key("policies"),
                height=150,
            )

            policy_ids = [p.strip() for p in policies_text.split('\n') if p.strip()]

        # Validation
        if not framework:
            st.warning("Compliance framework is required")
            return None

        if not policy_ids:
            st.warning("At least one policy must be selected")
            return None

        return (framework, policy_ids)

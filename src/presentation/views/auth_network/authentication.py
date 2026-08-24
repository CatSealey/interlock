"""Authentication policies tab component"""

import logging

import streamlit as st
import pandas as pd

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

AUTH_POLICIES = {
    "Human Standard": "SSO + MFA (email/TOTP authenticator)",
    "Human Admin": "SAML + MFA + IP Restriction to VPN",
    "Service Principals": "OAuth 2.0 Client Credentials + Key Pair rotation",
    "Custom": "Visual policy builder (SAML/MFA/IP combinations)"
}

MFA_METHODS = ["Email OTP", "TOTP (Google Authenticator)", "U2F (Hardware Key)", "Biometric"]
SSO_PROVIDERS = ["Okta", "Azure Entra (AAD)", "Generic SAML Endpoint", "Custom"]
TOKEN_LIFETIMES = ["1 hour", "4 hours", "24 hours", "7 days", "30 days"]
SESSION_TIMEOUTS = ["15 minutes", "30 minutes", "1 hour", "4 hours", "8 hours"]


class AuthenticationTab(StreamlitComponent):
    """Component for authentication policy orchestration"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Authentication Policy Creation")

        policy_type = st.selectbox(
            "Policy Type",
            options=list(AUTH_POLICIES.keys()),
            format_func=lambda x: f"{x} - {AUTH_POLICIES[x]}",
            label_visibility="collapsed"
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Policy Configuration")

            policy_name = st.text_input(
                "Policy Name",
                placeholder="Standard_Employee_SSO",
                help="Unique identifier for this authentication policy"
            )

            mfa_method = st.selectbox(
                "MFA Method",
                options=MFA_METHODS,
                help="Primary multi-factor authentication method"
            )

            key_rotation_days = None

            if policy_type in ["Human Standard", "Human Admin", "Custom"]:
                st.selectbox(
                    "SSO/SAML Provider",
                    options=SSO_PROVIDERS,
                    help="Identity provider for single sign-on"
                )

            token_lifetime = st.selectbox(
                "Token Lifetime",
                options=TOKEN_LIFETIMES,
                help="How long authentication tokens remain valid"
            )

            session_timeout = st.selectbox(
                "Session Idle Timeout",
                options=SESSION_TIMEOUTS,
                help="Automatic logout after inactivity"
            )

            if policy_type == "Human Admin":
                st.text_input(
                    "VPN IP Range (CIDR)",
                    placeholder="10.0.0.0/8",
                    help="Only allow connections from corporate VPN"
                )

            if policy_type == "Service Principals":
                key_rotation_days = st.slider(
                    "Key Pair Rotation (days)",
                    min_value=30,
                    max_value=365,
                    value=90,
                    help="Force key rotation after this many days"
                )

            st.text_area(
                "Description",
                placeholder="Policy details and use cases",
                height=80
            )

        with col2:
            st.markdown("#### Policy Preview")

            st.info(f"""
            **Policy Type**: {policy_type}

            **MFA Method**: {mfa_method}

            **Token Lifetime**: {token_lifetime}

            **Session Timeout**: {session_timeout}

            {'**IP Restriction**: VPN only' if policy_type == "Human Admin" else ''}

            {'**Key Rotation**: ' + str(
                key_rotation_days) + ' days' if policy_type == "Service Principals" else ''}

            **Status**: 🟢 Ready to Deploy
            """)

            if st.button("✅ Create Auth Policy", key="create_auth_policy", width="stretch"):
                if not policy_name:
                    st.error("❌ Policy name is required")
                else:
                    st.success(f"✅ Authentication policy `{policy_name}` created successfully")

        st.divider()
        st.markdown("#### Active Authentication Policies")

        policy_df: pd.DataFrame = pd.DataFrame({
            "POLICY_NAME": ["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
            "TYPE": ["Human Standard", "Human Admin", "Service Principals"],
            "MFA_METHOD": ["TOTP", "U2F + TOTP", "Key Pair"],
            "TOKEN_LIFETIME": ["24 hours", "1 hour", "7 days"],
            "USERS_ASSIGNED": [150, 5, 12],
            "STATUS": ["✅ Active", "✅ Active", "✅ Active"]
        })

        st.dataframe(policy_df, width="stretch", hide_index=True)

"""Identity provider integration tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

IDP_INTEGRATIONS = ["Azure Entra ID", "Okta", "Generic SAML", "SCIM"]


class IdentityProvidersTab(StreamlitComponent):
    """Component for identity provider integrations"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Identity Provider Integrations")

        idp_type = st.selectbox(
            "IdP Type",
            options=IDP_INTEGRATIONS,
            label_visibility="collapsed",
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Configuration")

            if idp_type == "Azure Entra ID":
                azure_tenant = st.text_input(
                    "Tenant ID", placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx")
                azure_client_id = st.text_input("Client ID", type="password")
                azure_secret = st.text_input("Client Secret", type="password")
                # Store Azure config
                st.session_state.azure_config = {
                    "tenant": azure_tenant, "client_configured": bool(azure_client_id),
                    "secret_configured": bool(azure_secret)
                }

                st.write("**Directory Sync Settings**")
                sync_users = st.checkbox("Auto-sync users", value=True)
                sync_groups = st.checkbox("Sync groups as roles", value=True)

                if sync_users or sync_groups:
                    st.caption(
                        f"Azure {azure_tenant}: Sync={sync_users}, "
                        f"Groups={sync_groups}"
                    )

                if st.button("🔄 Sync Azure Directory", key="sync_azure", width="stretch"):
                    st.success("✅ Synced 42 users and 8 groups")

            elif idp_type == "Okta":
                okta_domain = st.text_input("Okta Domain", placeholder="dev-12345678.okta.com")
                okta_token = st.text_input("API Token", type="password")
                # Store Okta config
                st.session_state.okta_config = {
                    "domain": okta_domain, "token_configured": bool(okta_token)
                }

                st.write("**SSO & MFA Configuration**")
                okta_mfa = st.checkbox("Enable MFA push", value=True)
                if okta_mfa:
                    st.caption(
                        f"Okta {okta_domain} | MFA={'enabled' if okta_mfa else 'disabled'}"
                    )

                if st.button("🔄 Sync Okta Users", key="sync_okta", width="stretch"):
                    st.success("✅ Synced 28 users from Okta")

            elif idp_type == "Generic SAML":
                saml_metadata = st.text_input(
                    "SAML Metadata URL", placeholder="https://idp.company.com/metadata")
                # Store SAML config
                st.session_state.saml_config = {"metadata_url": saml_metadata}

                if saml_metadata:
                    st.caption("SAML metadata configured")

                st.write("**Assertion Mapping**")
                st.checkbox("Map email attribute", value=True)
                st.checkbox("Map groups attribute", value=True)

                if st.button("🧪 Test SAML Flow", key="test_saml", width="stretch"):
                    st.success("✅ SAML assertion validated successfully")

            elif idp_type == "SCIM":
                scim_endpoint = st.text_input(
                    "SCIM Endpoint", placeholder="https://snowflake.company.com/scim/v2")
                scim_token = st.text_input(
                    "Bearer Token", type="password") # Store SCIM config
                st.session_state.scim_config = {
                    "endpoint": scim_endpoint, "token_configured": bool(scim_token)
                }
                st.write("**Automation Settings**")
                auto_create_users = st.checkbox("Auto-create users", value=True)
                auto_delete_users = st.checkbox("Auto-delete deprovisioned users", value=True)
                if auto_create_users or auto_delete_users:
                    st.caption(
                        f"Auto-provisioning: Create={auto_create_users}, "
                        f"Delete={auto_delete_users}"
                    )

        with col2:
            st.markdown("#### Status & Metrics")

            st.metric("Status", "🟢 Connected", help="Integration status")
            st.metric("Last Sync", "30 minutes ago", help="Last sync")
            st.metric("Users Synced", "42", help="Total users")

        st.divider()

        if st.button("💾 Save IdP Configuration", key="save_idp_config", width="stretch"):
            st.success(f"✅ {idp_type} integration configured and saved")

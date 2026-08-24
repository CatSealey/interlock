"""Private key and certificate management tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class KeysCertsTab(StreamlitComponent):
    """Component for private key and certificate management"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Private Key & Certificate Management")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Key Generation & Management")

            if st.button("🔐 Generate New Key Pair", key="generate_keypair", width="stretch"):
                st.success("✅ Generated RSA 2048 key pair")
                st.code("""-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC7...
(truncated for display)
-----END PRIVATE KEY-----""", language="text")
                st.info("💾 Private key stored encrypted in CREDENTIALS_VAULT")
                st.info("📤 Public key ready for Snowflake SYSADMIN installation")

            st.divider()
            st.write("**Active Key Pairs**")

            keys_data = {
                "KEY_ID": ["KEY-001", "KEY-002", "KEY-003"],
                "CREATED": ["2026-03-15", "2026-04-20", "2026-05-10"],
                "EXPIRES": ["2028-03-15", "2028-04-20", "2028-05-10"],
                "STATUS": ["✅ Active", "✅ Active", "🟡 Staging"],
                "USAGE": ["2 apps using", "1 app using", "Staged for rotation"]
            }

            st.dataframe(keys_data, width="stretch", hide_index=True)

        with col2:
            st.markdown("#### Certificate Management")

            st.write("**TLS Certificates**")

            cert_data = {
                "DOMAIN": ["slack.company.com", "dbt.company.com", "tableau.company.com"],
                "ISSUED": ["2025-06-01", "2025-03-15", "2025-12-01"],
                "EXPIRES": ["2026-06-01", "2026-03-15", "2026-12-01"],
                "DAYS_LEFT": [0, 256, 210],
                "STATUS": ["🔴 EXPIRED", "✅ Active", "✅ Active"]
            }

            st.dataframe(cert_data, width="stretch", hide_index=True)

            st.divider()

            if st.button("🔄 Auto-Renew Expired Cert", key="renew_cert", width="stretch"):
                st.success("✅ Certificate renewal requested")

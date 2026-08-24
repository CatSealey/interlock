"""Testing, validation, and security contexts tab component"""

import logging
from typing import Union

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class AuditTab(StreamlitComponent):
    """Component for policy testing, validation, and security contexts"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        tabs = st.tabs(["🎯 Security Contexts", "🧪 Testing & Validation"])

        with tabs[0]:
            self._render_security_contexts()

        with tabs[1]:
            self._render_testing_validation()

    def _render_security_contexts(self) -> None:
        """Render combined auth + network security contexts"""
        st.markdown("#### Security Contexts - Combined Auth + Network")

        st.info("""
        🎯 **Security Contexts** combine authentication policies with network policies
        to create complete security profiles for different user types.
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Create Security Context")

            context_name = st.text_input(
                "Context Name",
                placeholder="Internal_Developer",
                help="Name for this security context"
            )

            selected_auth = st.selectbox(
                "Select Auth Policy",
                options=["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
                key="context_auth",
                label_visibility="collapsed"
            )

            selected_network = st.selectbox(
                "Select Network Policy",
                options=["Corporate_Office", "Admin_VPN_Only", "Partner_Restricted"],
                key="context_network",
                label_visibility="collapsed"
            )

            st.text_area(
                "Use Case Description",
                placeholder="Who uses this context and why?",
                height=80
            )

            if st.button("✅ Create Security Context", key="create_context", width="stretch"):
                if not all([context_name, selected_auth, selected_network]):
                    st.error("❌ All fields are required")
                else:
                    st.success(f"✅ Security context `{context_name}` created")

        with col2:
            st.markdown("#### Pre-Built Context Templates")

            templates: dict[str, dict[str, Union[str, int]]] = {
                "🧑‍💻 Internal Developer": {
                    "Auth": "Human Standard",
                    "Network": "Corporate Office",
                    "Users": 80
                },
                "📊 External Analyst": {
                    "Auth": "Service Principals",
                    "Network": "Partner Network",
                    "Users": 15
                },
                "🔐 Admin Break-Glass": {
                    "Auth": "Human Admin",
                    "Network": "Admin VPN Only",
                    "Users": 5
                },
                "🤖 Service Account": {
                    "Auth": "Service Principals",
                    "Network": "Corporate Office",
                    "Users": 12
                }
            }

            for template_name, details in templates.items():
                with st.expander(template_name):
                    st.write(f"**Auth Policy**: {details['Auth']}")
                    st.write(f"**Network Policy**: {details['Network']}")
                    st.write(f"**Users**: {details['Users']}")

    def _render_testing_validation(self) -> None:
        """Render policy testing and validation"""
        st.markdown("#### Policy Testing & Validation")

        st.info("""
        🧪 **Test Policies** before deploying to production.
        Simulate authentication flows and verify network restrictions.
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Test Configuration")

            test_policy = st.selectbox(
                "Select Policy to Test",
                options=["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
                key="test_policy",
                label_visibility="collapsed"
            )

            test_user = st.selectbox(
                "Test User",
                options=[
                    "john.doe@company.com",
                    "jane.smith@company.com",
                    "service-account@company.com"],
                key="test_user",
                label_visibility="collapsed"
            )

            test_scenario = st.selectbox(
                "Test Scenario",
                options=[
                    "Normal Login",
                    "MFA Verification",
                    "Expired Credentials",
                    "Blocked IP Address",
                    "Rate Limit Exceeded",
                    "Timezone Restriction"
                ],
                key="test_scenario",
                label_visibility="collapsed"
            )

        with col2:
            st.markdown("#### Test Results")

            if st.button("🧪 Run Test", key="run_policy_test", width="stretch"):
                with st.spinner("Testing policy..."):
                    st.success(f"✅ Policy: {test_policy}")
                    st.success(f"✅ User: {test_user}")
                    st.info(f"📋 Scenario: {test_scenario}")

                    if test_scenario == "Normal Login":
                        st.success("✅ Auth Flow: SUCCESS")
                        st.success("✅ Network Check: ALLOWED")
                        st.success("✅ Permissions: GRANTED")
                    elif test_scenario == "Expired Credentials":
                        st.error("🔴 Auth Flow: FAILED (Credentials expired)")
                        st.error("🔴 Network Check: N/A")
                        st.error("🔴 Permissions: DENIED")
                    elif test_scenario == "Blocked IP Address":
                        st.error("🔴 Auth Flow: PASSED")
                        st.error("🔴 Network Check: BLOCKED (IP not in whitelist)")
                        st.error("🔴 Permissions: DENIED")
                    else:
                        st.warning(f"⚠️ Scenario: {test_scenario} - Partial Access")

        st.divider()
        st.markdown("#### Test History")

        test_df: pd.DataFrame = pd.DataFrame({
            "POLICY": ["Standard_Employee_SSO", "Admin_Break_Glass", "Service_Account_OAuth"],
            "TEST_SCENARIO": ["Normal Login", "Expired Credentials", "Rate Limit"],
            "RESULT": ["✅ PASS", "✅ PASS", "✅ PASS"],
            "LAST_RUN": ["2026-06-05 14:30", "2026-06-04 09:15", "2026-06-03 16:45"]
        })

        st.dataframe(test_df, width="stretch", hide_index=True)

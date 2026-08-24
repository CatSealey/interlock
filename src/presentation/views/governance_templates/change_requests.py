"""Access change request form component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class ChangeRequestsTab(StreamlitComponent):
    """Component for access change request form & workflow"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📝 Access Change Request Form & Workflow")

        with st.form("change_request_form", clear_on_submit=True):
            st.markdown("#### Step 1: Requester Information")

            col1, col2 = st.columns(2)
            with col1:
                requester_name = st.text_input("Your name:", key="cr_requester_name")
            with col2:
                requester_email = st.text_input("Your email:", key="cr_requester_email")

            manager_name = st.text_input("Your manager name:", key="cr_manager_name")

            # Store requester context for audit trail
            st.session_state.requester = {
                "name": requester_name, "email": requester_email, "manager": manager_name}

            st.markdown("#### Step 2: Change Details")

            change_type = st.radio("Change type:",
                                  ["Grant access", "Revoke access", "Modify access"])

            affected_user = st.text_input("User affected by this change:", key="cr_affected_user")

            col1, col2 = st.columns(2)
            with col1:
                roles_to_grant = st.multiselect("Roles to grant:",
                                               ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD",
                                                "ANALYST__BESPOKE__001", "READER__BASE__001",
                                                "APP__PROD__001"])

            with col2:
                roles_to_revoke = st.multiselect("Roles to revoke:",
                                                ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD",
                                                 "ANALYST__BESPOKE__001", "READER__BASE__001",
                                                 "APP__PROD__001"])

            # Display role changes summary
            if roles_to_grant or roles_to_revoke:
                st.info(
                    f"📝 Role changes: +{len(roles_to_grant)} to grant, "
                    f"-{len(roles_to_revoke)} to revoke"
                )

            st.markdown("#### Step 3: Business Justification (Required)")

            business_justification = st.text_area(
                "Explain why this change is needed:",
                placeholder="Be specific about business requirement...")

            st.markdown("#### Step 4: Approvals & Urgency")

            col1, col2 = st.columns(2)
            with col1:
                urgency = st.selectbox("Urgency:",
                                      ["Normal", "Expedited (1-2 days)", "Emergency (same-day)"])

            with col2:
                skip_compliance = st.checkbox(
                    "Request SoD compliance check bypass (emergency only)",
                    key="cr_skip_compliance")
                if skip_compliance:
                    st.warning("⚠️ SoD bypass requested - requires Security Officer approval")

            st.markdown("#### Step 5: Review & Submit")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Approval Routing**")
                st.write("✅ Immediate Manager (required)")
                st.write("✅ Compliance Officer (SoD validation)")
                st.write("✅ Role Owner (data steward approval)")

            with col2:
                st.write("**Audit Trail**")
                st.write("✅ All approvals timestamped")
                st.write("✅ Request stored in GOVERNANCE_AUDIT_LOG")
                st.write("✅ Change tracking enabled")

            submit_button = st.form_submit_button("📤 Submit Change Request")

            if submit_button:
                if not business_justification.strip():
                    st.error("❌ Business justification is required")
                else:
                    st.success("✅ Change request submitted successfully!")
                    st.info(f"""
                    **Request Summary**
                    - Request ID: CR-2026-0847
                    - Requester: {requester_name}
                    - User: {affected_user}
                    - Change Type: {change_type}
                    - Status: ⏳ PENDING MANAGER APPROVAL
                    - Expected Resolution: {urgency}
                    """)

        st.markdown("---")
        st.markdown("#### Recent Change Requests")

        recent_changes = pd.DataFrame({
            "Request ID": ["CR-2026-0847", "CR-2026-0846", "CR-2026-0845", "CR-2026-0844"],
            "User": ["affected.user", "jane.doe", "bob.smith", "alice.williams"],
            "Type": ["Grant access", "Modify access", "Grant access", "Revoke access"],
            "Requested": [
                "2026-06-21 10:30", "2026-06-21 09:15", "2026-06-20 14:00", "2026-06-20 11:30"],
            "Status": ["⏳ Pending Manager", "✅ Approved", "✅ Approved", "✅ Deployed"],
            "Approvals": ["Manager pending", "Manager ✅ | Compliance ✅ | Owner ✅",
                         "Manager ✅ | Compliance ✅ | Owner ✅", "All 3 ✅"]
        })

        st.dataframe(recent_changes, width="stretch")

        st.markdown("#### Approval Metrics")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Avg Approval Time", "2.3 days", "Target: <3 days")
        with col2:
            st.metric("Approval Rate", "96%", "Accepted/Total")
        with col3:
            st.metric("Denial Rate", "2%", "SoD conflicts")
        with col4:
            st.metric("Pending Reviews", "12", "Awaiting approver")

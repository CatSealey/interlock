"""Bespoke role approval form component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class ApprovalsTab(StreamlitComponent):
    """Component for bespoke role approval form & exception management"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🔐 Bespoke Role Approval Form & Exception Management")

        with st.form("bespoke_role_form", clear_on_submit=True):
            st.markdown("#### Step 1: Exception Details")

            col1, col2 = st.columns(2)
            with col1:
                user_name = st.text_input("User requiring exception:", key="bespoke_user_name")
            with col2:
                user_department = st.text_input("Department:", key="bespoke_user_dept")
                st.session_state["bespoke_user_department"] = user_department
                st.caption(f"Department: {user_department or 'unassigned'}")

            st.markdown("#### Step 2: Custom Privilege Requirements")

            privilege_detail = st.text_area(
                "Describe the custom privilege needed (be detailed):",
                placeholder="Example: SELECT + INSERT on sensitive financial " \
                "data to support month-end close process..."
            )

            st.markdown("#### Step 3: Business Justification (Critical)")

            business_justif = st.text_area(
                "Business justification (must be compelling):",
                placeholder="Explain why standard roles cannot fulfill this requirement..."
            )

            st.markdown("#### Step 4: Risk Assessment")

            col1, col2 = st.columns(2)
            with col1:
                risk_level = st.select_slider("Risk level:", ["Low", "Medium", "High", "Critical"])
            with col2:
                exposure = st.text_input(
                    "Potential data exposure (if abused):", key="bespoke_exposure")
                st.session_state["bespoke_exposure"] = exposure
                st.caption(f"Exposure: {exposure or 'not specified'}")

            st.markdown("#### Step 5: Mitigation Controls")

            mitigation = st.text_area(
                "Describe controls to prevent abuse:",
                placeholder="Example: Daily audit logs, role limited to 90 days, " \
                "monthly review by data owner..."
            )

            st.markdown("#### Step 6: Expiration & Review")

            col1, col2 = st.columns(2)
            with col1:
                expiration_days = st.slider("Expiration (days, max 90):", 1, 90, 30)
                st.caption(f"Expiration: {expiration_days} days")
            with col2:
                review_freq = st.selectbox(
                    "Review frequency:", ["Monthly", "Quarterly", "Semi-annually"])
                st.session_state["bespoke_review_freq"] = review_freq
                st.caption(f"Review cadence: {review_freq}")

            st.markdown("#### Step 7: Required Approvals")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.write("**Business Owner**")
                bo_name = st.text_input("Name:", key="bespoke_bo_name")
                st.session_state["bespoke_bo_name"] = bo_name
                st.caption(f"Business owner: {bo_name or 'pending'}")
                bo_signed = st.checkbox("Approved ✓", key="bespoke_bo_signed")

            with col2:
                st.write("**Compliance Officer**")
                co_name = st.text_input("Name:", key="bespoke_co_name")
                st.session_state["bespoke_co_name"] = co_name
                st.caption(f"Compliance owner: {co_name or 'pending'}")
                co_signed = st.checkbox("Approved ✓", key="bespoke_co_signed")

            with col3:
                st.write("**CISO**")
                ciso_name = st.text_input("Name:", key="bespoke_ciso_name")
                st.session_state["bespoke_ciso_name"] = ciso_name
                st.caption(f"CISO: {ciso_name or 'pending'}")
                ciso_signed = st.checkbox("Approved ✓", key="bespoke_ciso_signed")

            submit_bespoke = st.form_submit_button("📤 Submit Bespoke Role Request")

            if submit_bespoke:
                if not privilege_detail.strip() or not business_justif.strip(
                ) or not mitigation.strip():
                    st.error("❌ All fields required")
                elif not (bo_signed and co_signed and ciso_signed):
                    st.error("❌ All 3 approvals required")
                else:
                    st.success("✅ Bespoke role request submitted!")
                    st.info(f"""
                    **Request Summary**
                    - User: {user_name}
                    - Department: {user_department}
                    - Risk: {risk_level}
                    - Exposure: {exposure}
                    - Review frequency: {review_freq}
                    - Expiration: {expiration_days} days
                    - Business owner: {bo_name}
                    - Compliance owner: {co_name}
                    - CISO: {ciso_name}
                    - Status: ✅ APPROVED (all 3 signatures obtained)
                    - Created: BESPOKE__EXCEPTION__0847
                    """)

        st.markdown("---")
        st.markdown("#### Active Bespoke Role Exceptions")

        bespoke_roles = pd.DataFrame({
            "Role": [
                "BESPOKE__EXCEPTION__001", "BESPOKE__EXCEPTION__002", "BESPOKE__EXCEPTION__003"],
            "User": ["john.smith", "jane.doe", "bob.johnson"],
            "Purpose": [
                "SELECT + INSERT on FINANCIAL_DATA (month-end close)",
                "DELETE privilege on TEMP_TABLES (data cleanup)",
                "TRUNCATE on DEV_DB (testing automation)"
            ],
            "Created": ["2026-04-01", "2026-05-15", "2026-06-01"],
            "Expires": ["2026-07-01", "2026-08-14", "2026-08-31"],
            "Days Left": [10, 54, 71],
            "Status": ["✅ Active", "✅ Active", "✅ Active"],
            "Risk": ["HIGH", "MEDIUM", "LOW"]
        })

        st.dataframe(bespoke_roles, width="stretch")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Expiration Alerts**")
            st.warning("⚠️ BESPOKE__EXCEPTION__001 expires in 10 days (2026-07-01)")
            st.info("ℹ️ BESPOKE__EXCEPTION__002 expires in 54 days (2026-08-14)")

        with col2:
            st.markdown("**Quarterly Reviews**")
            st.write("✅ Q2 review: 3/3 exceptions reviewed (100%)")
            st.write("⏳ Q3 review due: 2026-07-01")
            st.write("- BESPOKE__EXCEPTION__001: Review required (expiring)")
            st.write("- BESPOKE__EXCEPTION__002: Routine review")
            st.write("- BESPOKE__EXCEPTION__003: Routine review")

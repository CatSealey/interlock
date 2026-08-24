"""Training & onboarding materials component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class TrainingTab(StreamlitComponent):
    """Component for training & onboarding materials"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🎓 Training & Onboarding Materials")

        st.markdown("#### Governance Administrator Onboarding Checklist")

        onboarding_checklist = pd.DataFrame({
            "Phase": [
                "Week 1",
                "Week 1",
                "Week 1",
                "Week 2",
                "Week 2",
                "Week 3",
                "Week 3",
                "Week 4"
            ],
            "Task": [
                "Understanding RBAC Model & Naming Conventions",
                "Understanding RLS & When to Apply It",
                "Understanding SoD & Conflict Detection",
                "First Access Request: File & Approve",
                "Shadow: Monitor & Escalation Procedures",
                "First Health Check: Run & Interpret Results",
                "First Monitoring Alert: Detect & Resolve",
                "Certification Exam: Governance Fundamentals"
            ],
            "Training Material": [
                "RBAC_Training_Video_Part1.mp4 (15 min) + RBAC_Design_Guide.pdf",
                "RLS_Implementation_Guide.pdf + RLS_Examples_by_Industry.md",
                "SoD_Framework_Guide.pdf + Conflict_Matrices.xlsx",
                "Access_Change_Request_Procedure.pdf",
                "Escalation_Procedures.md",
                "Health_Checks_Procedure.pdf",
                "Alert_Handling_Runbook.md",
                "Certification_Exam.pdf (30 questions)"
            ],
            "Duration": [
                "4 hours", "2 hours", "3 hours", "2 hours",
                "4 hours", "3 hours", "2 hours", "1 hour"],
            "Status": [
                "Scheduled", "Scheduled", "Scheduled", "Scheduled",
                "Scheduled", "Scheduled", "Scheduled", "Scheduled"]
        })

        st.dataframe(onboarding_checklist, width="stretch")

        st.markdown("---")

        st.markdown("#### Training Resources")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Video Training**")
            videos = [
                "🎥 RBAC Fundamentals (15 min)",
                "🎥 RLS Policy Design (12 min)",
                "🎥 SoD Conflict Detection (10 min)",
                "🎥 Access Review Program (8 min)",
                "🎥 Health Checks Deep Dive (18 min)"
            ]
            for video in videos:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.write(video)
                with col_b:
                    if st.button("▶️", key=f"play_{video}"):
                        st.info("Video player would open here")

        with col2:
            st.markdown("**Documentation**")
            docs = [
                "📖 RBAC Design Guide (12 pages)",
                "📖 RLS Implementation Guide (8 pages)",
                "📖 SoD Framework Guide (10 pages)",
                "📖 Best Practices Library (25 pages)",
                "📖 Troubleshooting Guide (6 pages)"
            ]
            for doc in docs:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.write(doc)
                with col_b:
                    if st.button("📥", key=f"download_{doc}"):
                        st.success("Document ready for download")

        st.markdown("---")

        st.markdown("#### Hands-On Learning: Practice Environment")

        st.markdown("""
**Test Scenario 1: Create & Deploy a Simple Role**
- Create role: PRACTICE__ENGINEER__DEV
- Assign user: practice.user@company.com
- Test access: Can user query SANDBOX_DB?
- Expected outcome: ✅ PASS (user gains access)

**Test Scenario 2: Detect & Resolve SoD Conflict**
- User john.smith has APPROVER role
- Request: Grant TRADER role
- Expected: ❌ BLOCKED (SoD conflict)
- Action: Request exception with 2 signatures
- Expected outcome: ✅ Exception approved & role granted

**Test Scenario 3: Run Health Check & Fix Issues**
- Run Health Check: Compliance scan
- Expected findings: 3 orphaned roles, 5 overdue reviews
- Actions: Delete orphaned roles, complete reviews
- Expected outcome: ✅ Health score improves to 95+
        """)

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("🏃 Start Test Scenario 1"):
                st.info("Test environment provisioned. Practice role created.")

        with col2:
            if st.button("🏃 Start Test Scenario 2"):
                st.info("Test user john.smith created. SoD conflict ready to detect.")

        with col3:
            if st.button("🏃 Start Test Scenario 3"):
                st.info("Health check environment ready. Start the scan.")

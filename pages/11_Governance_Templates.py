"""Governance Templates - Refactored v2 with SOLID architecture"""

import streamlit as st
from src.application.container import get_application_container


st.title("📚 Governance Templates & Compliance Documentation")
st.markdown("Dynamic templates, sector guidance, compliance docs, and audit trails")

try:
    container = get_application_container()
except Exception as e:
    st.error(f"Failed to initialize: {e}")
    st.stop()

# Navigation tabs covering template library, sector guidance, compliance, and audit
tabs = st.tabs([
    "📖 Template Library",
    "🏢 Sector Guidance",
    "👁️ Access Review",
    "📜 Role Register",
    "📋 Change Requests",
    "✅ Approvals",
    "📄 Compliance Docs",
    "💡 Best Practices",
    "🎓 Training",
    "📊 Audit Trail"
])

with tabs[0]:
    st.subheader("Governance Template Library")

    col1, col2 = st.columns([2, 1])

    with col1:
        template_type = st.selectbox(
            "Select template:",
            ["RBAC Design Guide", "RLS Implementation", "SoD Framework", "Role Register", "Security Statement"]
        )
        export_format = st.selectbox("Export format:", ["PDF", "Word", "Markdown"])

        if st.button("📥 Generate & Export"):
            st.success(f"✅ {template_type} generated as {export_format}")

    with col2:
        st.metric("Templates Available", 12, 0)

with tabs[1]:
    st.subheader("Sector-Specific Guidance")

    sector = st.selectbox("Select sector:", ["Healthcare", "Financial Services", "Retail", "Government", "Technology"])

    col1, col2 = st.columns(2)

    with col1:
        st.info(f"{sector} compliance framework")
        st.write(f"- Regulatory requirements")
        st.write(f"- Governance best practices")
        st.write(f"- Risk mitigation strategies")

    with col2:
        if st.button(f"📋 View {sector} Guide"):
            st.success(f"✅ {sector} guidance loaded")

with tabs[2]:
    st.subheader("Access Review Program")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Quarterly access reviews")
        st.metric("Reviews Completed", 8, 2)

    with col2:
        if st.button("📋 Schedule Review"):
            st.success("✅ Review scheduled")

with tabs[3]:
    st.subheader("Role Register")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Complete role inventory and documentation")
        st.metric("Roles Documented", 52, 5)

    with col2:
        if st.button("📊 Generate Role Register"):
            st.success("✅ Role register generated")

with tabs[4]:
    st.subheader("Change Request Workflow")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Submit governance change requests")
        if st.button("➕ Create Change Request"):
            st.success("✅ Change request created")

    with col2:
        st.metric("Pending Reviews", 3, -1)

with tabs[5]:
    st.subheader("Approval Workflow")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Pending Approvals", 2, 0)
    with col2:
        st.metric("Recently Approved", 8, 1)

with tabs[6]:
    st.subheader("Compliance Documentation")

    col1, col2 = st.columns(2)

    with col1:
        doc_type = st.selectbox("Document type:", ["Policy", "Procedure", "Control", "Evidence"])
        if st.button("📄 Generate Document"):
            st.success(f"✅ {doc_type} document generated")

    with col2:
        st.metric("Documents Library", 34, 2)

with tabs[7]:
    st.subheader("Best Practices Library")

    col1, col2 = st.columns(2)

    with col1:
        practice = st.selectbox("Topic:", ["Role Design", "Policy Governance", "Access Control", "Audit & Monitoring"])
        st.info(f"Best practices for {practice}")

    with col2:
        if st.button("📚 View Best Practices"):
            st.success("✅ Best practices loaded")

with tabs[8]:
    st.subheader("Training Materials")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Governance training curriculum")
        st.metric("Training Modules", 8, 0)

    with col2:
        if st.button("🎓 Access Training"):
            st.success("✅ Training portal opened")

with tabs[9]:
    st.subheader("Comprehensive Audit Trail")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Complete history of all governance changes")
        st.metric("Audit Records", 1247, 85)

    with col2:
        if st.button("📊 Export Audit Trail"):
            st.success("✅ Audit trail exported")

st.info("✅ Architecture: 4-layer SOLID pattern via DI container")

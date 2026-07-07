"""
InterLock Home Page - Real Snowflake Status

Shows actual setup status and allows real operations.
"""

import streamlit as st
from src.infrastructure.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.snowflake.setup_service import SetupService

st.set_page_config(
    page_title="InterLock Home",
    page_icon="🏠",
    layout="wide",
)

# ============================================================================
# INITIALIZE SERVICES
# ============================================================================
@st.cache_resource
def get_client():
    """Get Snowflake client (cached)."""
    return SnowflakeClient()

@st.cache_resource
def get_setup_service():
    """Get setup service (cached)."""
    client = get_client()
    return SetupService(client)

client = get_client()
setup_service = get_setup_service()

# ============================================================================
# GET SETUP STATUS
# ============================================================================
def get_status():
    """Get current setup status (with caching)."""
    return setup_service.check_all_stages()

# Refresh button to bypass cache
if st.query_params.get("refresh"):
    st.cache_resource.clear()
    st.query_params.clear()

status = get_status()
completed_stages = sum(1 for s in ['stage_1', 'stage_2', 'stage_3', 'stage_4']
                       if status[s]['complete'])
completion_pct = status['completion_pct']

# Extract stage details for use throughout the page
stage_1 = status['stage_1']
stage_2 = status['stage_2']
stage_3 = status['stage_3']
stage_4 = status['stage_4']

# ============================================================================
# HEADER
# ============================================================================
st.title("🏠 InterLock Home")

# ============================================================================
# SETUP WIZARD STATE
# ============================================================================
if 'setup_wizard_active' not in st.session_state:
    st.session_state.setup_wizard_active = False

if 'setup_step' not in st.session_state:
    st.session_state.setup_step = 1

# ============================================================================
# SETUP SECTION (Only if not complete)
# ============================================================================
if completion_pct < 100:
    st.markdown("## ⚙️ Setup Required")

    col1, col2, col3 = st.columns([2, 0.8, 0.8])

    with col1:
        if st.button("🚀 Start Setup Wizard", key="start_wizard", use_container_width=True):
            st.session_state.setup_wizard_active = True
            st.session_state.setup_step = 1 if completion_pct == 0 else (
                2 if not stage_2['complete'] else (
                3 if not stage_3['complete'] else 4
            ))

        # Help section under wizard button
        with st.expander("❓ Need Help?", expanded=False):
            st.markdown("""
            ### Common Questions

            **Q: What does each stage do?**

            - **Stage 1**: Verify Snowflake Native App context is available
            - **Stage 2**: Create governance database and schema
            - **Stage 3**: Create 9 control tables for RBAC, RLS, SoD data
            - **Stage 4**: Grant permissions to access account metadata and execute commands

            **Q: Can I skip any stages?**

            No, all stages are required for full functionality.

            **Q: How long does setup take?**

            Stages 1-3 take 1-2 minutes total. Stage 4 (permissions) takes 2-5 minutes to approve.

            **Q: What if something fails?**

            Click "Start Setup Wizard" again - it will resume from where it left off and automatically skip completed stages.
            """)

    with col2:
        st.metric("Completion", f"{completion_pct}%", delta=None)

    with col3:
        status_text = f"{completed_stages}/4"
        st.metric("Stages", status_text, delta=None)

    st.divider()

else:
    st.success("✅ Setup Complete", icon="✓")
    st.divider()

# ============================================================================
# SETUP WIZARD DIALOG (Modal Popup)
# ============================================================================
@st.dialog("🧙 Setup Wizard", width="large")
def setup_wizard_dialog():
    """Wizard dialog for guided setup."""

    # Progress indicator
    step_labels = ["1️⃣ Credentials", "2️⃣ Database", "3️⃣ Tables", "4️⃣ Permissions"]
    progress_cols = st.columns(4, gap="small")
    for i, col in enumerate(progress_cols):
        with col:
            step_num = i + 1
            if step_num < st.session_state.setup_step:
                st.markdown("✅")
            elif step_num == st.session_state.setup_step:
                st.markdown("➡️")
            else:
                st.markdown("⭕")
            st.caption(step_labels[i])

    st.divider()

    # STEP 1: Credentials (info only)
    if st.session_state.setup_step >= 1:
        st.markdown("### 1️⃣ Credentials Configured")
        if stage_1['complete']:
            st.success(f"✅ Connected to Snowflake account: `{stage_1.get('account')}`")
        else:
            st.error(f"""
            ❌ {stage_1['message']}

            **This app requires running as a Snowflake Native App.**

            To deploy:
            1. Create a Native App package with the manifest.yml
            2. Install the app in your Snowflake account
            3. Launch from Snowflake

            For development testing, you can set environment variables:
            ```bash
            export SNOWFLAKE_ACCOUNT="xy12345.us-east-1"
            export SNOWFLAKE_USER="your_username"
            export SNOWFLAKE_PASSWORD="your_password"
            ```
            """)

        if st.session_state.setup_step == 1 and stage_1['complete']:
            col1, col2 = st.columns(2)
            with col2:
                if st.button("Next →", key="step1_next"):
                    st.session_state.setup_step = 2
                    st.rerun()

    # STEP 2: Database & Schema
    if st.session_state.setup_step >= 2:
        st.markdown("### 2️⃣ Create Database & Schema")
        if stage_2['complete']:
            st.success(f"✅ Database and schema ready!")
        else:
            st.markdown("""
            The app needs a database and schema to store governance data.
            Click the button below to create them automatically.
            """)
            if st.button("Create Database & Schema", key="wizard_create_db", use_container_width=True):
                with st.spinner("Creating database and schema..."):
                    success, message = setup_service.create_database_and_schema()
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        if st.session_state.setup_step == 2:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("← Back", key="step2_back"):
                    st.session_state.setup_step = 1
                    st.rerun()
            with col2:
                if stage_2['complete']:
                    if st.button("Next →", key="step2_next"):
                        st.session_state.setup_step = 3
                        st.rerun()

    # STEP 3: Control Tables
    if st.session_state.setup_step >= 3:
        st.markdown("### 3️⃣ Create Control Tables")
        if stage_3['complete']:
            st.success(f"✅ All control tables ready! ({stage_3['tables_found']}/9)")
        else:
            st.markdown("""
            The app needs 9 control tables to manage RBAC, RLS, and SoD policies.
            Click the button below to create them automatically.
            """)
            if st.button("Create Control Tables", key="wizard_create_tables", use_container_width=True):
                with st.spinner("Creating control tables..."):
                    success, message = setup_service.create_control_tables()
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        if st.session_state.setup_step == 3:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("← Back", key="step3_back"):
                    st.session_state.setup_step = 2
                    st.rerun()
            with col2:
                if stage_3['complete']:
                    if st.button("Next →", key="step3_next"):
                        st.session_state.setup_step = 4
                        st.rerun()

    # STEP 4: Permission Grants
    if st.session_state.setup_step >= 4:
        st.markdown("### 4️⃣ Grant Permissions")
        st.markdown("""
        InterLock needs permission to access your account metadata and execute governance commands.
        Click the buttons below to grant these permissions.
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Account Metadata Access**")
            if stage_4['account_metadata']:
                st.success("✅ Linked!")
            else:
                if st.button("🔗 Link Account Metadata", key="wizard_link_metadata", use_container_width=True):
                    try:
                        from snowflake.snowpark.context import get_active_session
                        session = get_active_session()
                        session.sql("""
                            SELECT SYSTEM$REQUEST_REFERENCE(
                                'account_metadata',
                                'account_metadata'
                            )
                        """).collect()
                        st.success("✅ Permission request sent!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

        with col2:
            st.markdown("**Governance Admin Role**")
            if stage_4['governance_admin']:
                st.success("✅ Linked!")
            else:
                if st.button("🔗 Link Governance Admin Role", key="wizard_link_admin", use_container_width=True):
                    try:
                        from snowflake.snowpark.context import get_active_session
                        session = get_active_session()
                        session.sql("""
                            SELECT SYSTEM$REQUEST_REFERENCE(
                                'governance_admin_role',
                                'governance_admin_role'
                            )
                        """).collect()
                        st.success("✅ Permission request sent!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

        if st.session_state.setup_step == 4:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("← Back", key="step4_back"):
                    st.session_state.setup_step = 3
                    st.rerun()
            with col2:
                if stage_4['complete']:
                    if st.button("✅ Setup Complete!", key="step4_complete", use_container_width=True):
                        st.session_state.setup_wizard_active = False
                        st.rerun()

# Show wizard dialog if active
if st.session_state.setup_wizard_active:
    setup_wizard_dialog()

# ============================================================================
# APP INDEX & HELPER (Always visible)
# ============================================================================
st.markdown("## 📚 Features & Navigation")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### 🔐 RBAC Orchestration
    Manage role-based access control across your Snowflake environment.
    - Create and manage roles
    - Assign users to roles
    - Track role usage and drift
    """)

    st.markdown("""
    ### 🚫 RLS & SoD Compliance
    Enforce row-level security and segregation of duties policies.
    - Define RLS policies
    - Configure SoD conflict rules
    - Request and approve exceptions
    """)

    st.markdown("""
    ### 📊 Governance Monitoring
    Real-time visibility into your governance state.
    - Monitor RBAC drift
    - Track privilege changes
    - View compliance metrics
    """)

with col2:
    st.markdown("""
    ### 📖 Knowledge Base
    Documentation and best practices for InterLock.
    - Feature guides
    - Setup troubleshooting
    - Security best practices
    - API reference
    """)

    st.markdown("""
    ### 🔍 Audit Trail
    Complete history of all governance changes.
    - Search audit logs
    - Filter by action, user, or date
    - Export compliance reports
    """)

    st.markdown("""
    ### ⚙️ Settings & Admin
    Manage app configuration and user permissions.
    - Connection settings
    - User roles and permissions
    - Notification preferences
    """)

st.divider()

st.markdown("### 🚀 Quick Start")
col1, col2, col3 = st.columns(3)

with col1:
    st.info("""
    **Step 1: Create a Role**
    Go to RBAC Orchestration and create your first managed role.
    """)

with col2:
    st.info("""
    **Step 2: Assign Users**
    Add users to roles and set expiration dates.
    """)

with col3:
    st.info("""
    **Step 3: Monitor**
    Check Governance Monitoring for drift and changes.
    """)

st.divider()

# ============================================================================
# FOOTER
# ============================================================================
col1, col2 = st.columns(2)
with col1:
    st.caption("InterLock v1.0.0")
with col2:
    st.caption("Snowflake Native App")

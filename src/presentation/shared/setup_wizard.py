"""Setup Wizard component"""

import logging
from typing import Any, Dict, Optional

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.infrastructure.provider_config import provider_display_name
from src.domain.core.exceptions import AppError

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class SetupWizardComponent(StreamlitComponent):
    """Component for setup wizard and status"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self, status: Optional[Dict[str, Any]] = None) -> None:
        """Render setup wizard"""
        default_status: Dict[str, Any] = {
            'stage_1': {'complete': False},
            'stage_2': {'complete': False},
            'stage_3': {'complete': False},
            'stage_4': {'complete': False},
            'completion_pct': 0
        }

        if status is None:
            # Get status from session state or provide default
            status = st.session_state.get('setup_status', default_status)

        if status is None:
            status = default_status

        completed_stages = sum(1 for s in ['stage_1', 'stage_2', 'stage_3', 'stage_4']
                               if status[s]['complete'])
        completion_pct = status['completion_pct']

        # Initialize wizard state
        if 'setup_wizard_active' not in st.session_state:
            st.session_state.setup_wizard_active = False
        if 'setup_step' not in st.session_state:
            st.session_state.setup_step = 1

        # Setup section
        if completion_pct < 100:
            st.markdown("## ⚙️ Setup Required")

            col1, col2, col3 = st.columns([2, 0.8, 0.8])

            with col1:
                if st.button("🚀 Start Setup Wizard", key="start_wizard", width="stretch"):
                    st.session_state.setup_wizard_active = True
                    st.session_state.setup_step = 1 if completion_pct == 0 else (
                        2 if not status['stage_2']['complete'] else (
                        3 if not status['stage_3']['complete'] else 4
                    ))

                with st.expander("❓ Need Help?", expanded=False):
                    st.markdown("""
                    ### Common Questions

                    **Q: What does each stage do?**
                    - **Stage 1**: Verify Snowflake Native App context
                    - **Stage 2**: Create governance database and schema
                    - **Stage 3**: Create required control tables (RBAC, Monitoring, and SCIM)
                    - **Stage 4**: Grant permissions for metadata access

                    **Q: Can I skip Any stages?**
                    No, all stages are required.

                    **Q: How long does setup take?**
                    Stages 1-3: 1-2 minutes. Stage 4: 2-5 minutes.

                    **Q: What if something fails?**
                    Click "Start Setup Wizard" again - it resumes automatically.
                    """)

            with col2:
                st.metric("Completion", f"{completion_pct}%")

            with col3:
                st.metric("Stages", f"{completed_stages}/4")

            st.divider()

        else:
            st.success("✅ Setup Complete")
            st.divider()

        # Show wizard dialog if active
        if st.session_state.setup_wizard_active:
            assert status is not None
            self._render_wizard_dialog(status)

    def _render_wizard_dialog(self, status: Dict[str, Any]) -> None:
        """Render the wizard dialog"""
        @st.dialog("🧙 Setup Wizard", width="large")
        def wizard_dialog():
            # Progress indicator
            """Execute the wizard dialog operation."""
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

            # Step 1: Credentials
            if st.session_state.setup_step >= 1:
                st.markdown("### 1️⃣ Credentials Configured")
                if status['stage_1']['complete']:
                    st.success(f"✅ Connected to {PROVIDER_NAME} account")
                else:
                    st.error("❌ Snowflake Native App context not available")

                if st.session_state.setup_step == 1 and status['stage_1']['complete']:
                    if st.button("Next →", key="step1_next"):
                        st.session_state.setup_step = 2
                        st.rerun()

            # Step 2: Database & Schema
            if st.session_state.setup_step >= 2:
                st.markdown("### 2️⃣ Create Database & Schema")
                if status['stage_2']['complete']:
                    st.success("✅ Database and schema ready!")
                else:
                    st.markdown("Click below to create database and schema:")
                    if st.button(
                        "Create Database & Schema", key="wizard_create_db", width="stretch"):
                        try:
                            setup_service = self.container.get('setup_service')
                            success, message = setup_service.create_database_and_schema()
                            if success:
                                st.success(f"✅ {message}")
                                st.cache_data.clear()
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                        except AppError as e:
                            st.error(f"❌ Error creating database: {str(e)}")

                if st.session_state.setup_step == 2:
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("← Back", key="step2_back"):
                            st.session_state.setup_step = 1
                            st.rerun()
                    with col2:
                        if status['stage_2']['complete']:
                            if st.button("Next →", key="step2_next"):
                                st.session_state.setup_step = 3
                                st.rerun()

            # Step 3: Control Tables
            if st.session_state.setup_step >= 3:
                st.markdown("### 3️⃣ Create Control Tables")

                # Show table count status
                found = status['stage_3'].get('tables_found', 0)
                expected = status['stage_3'].get('tables_expected', 0)

                if expected > 0:
                    delta = found - expected
                    st.metric(
                        "Tables Found", f"{found}/{expected}", delta=delta if delta != 0 else None)

                if status['stage_3']['complete']:
                    st.success(f"✅ All {expected} control tables ready!")
                else:
                    if status['stage_3'].get('invalid_tables'):
                        st.warning(
                            f"⚠️ Missing/Invalid Tables: {', '.join(
                                status['stage_3']['invalid_tables'])}")

                    st.markdown("Click below to create control tables:")
                    if st.button(
                        "Create Control Tables", key="wizard_create_tables", width="stretch"):
                        try:
                            setup_service = self.container.get('setup_service')
                            success, message = setup_service.create_control_tables()
                            if success:
                                st.success(f"✅ {message}")
                                st.cache_data.clear()
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                        except AppError as e:
                            st.error(f"❌ Error creating control tables: {str(e)}")

                if st.session_state.setup_step == 3:
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("← Back", key="step3_back"):
                            st.session_state.setup_step = 2
                            st.rerun()
                    with col2:
                        if status['stage_3']['complete']:
                            if st.button("Next →", key="step3_next"):
                                st.session_state.setup_step = 4
                                st.rerun()

            # Step 4: Permissions
            if st.session_state.setup_step >= 4:
                st.markdown("### 4️⃣ Grant Permissions")
                st.markdown("Grant permissions for metadata access:")

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Grant Permissions**")
                    if status['stage_4'].get(
                        'account_metadata') and status['stage_4'].get('governance_admin'):
                        st.success("✅ All permissions granted!")
                    else:
                        if st.button(
                            "🔐 Grant Permissions", key="wizard_grant_perms", width="stretch"):
                            try:
                                setup_service = self.container.get('setup_service')
                                success, message = setup_service.grant_permissions()
                                if success:
                                    st.success(f"✅ {message}")
                                    st.cache_data.clear()
                                    st.rerun()
                                else:
                                    st.error(f"❌ {message}")
                            except AppError as e:
                                st.error(f"❌ Error granting permissions: {str(e)}")

                with col2:
                    st.markdown("**Verify Access**")
                    if st.button(
                        "🔍 Verify Permissions", key="wizard_verify_perms", width="stretch"):
                        try:
                            setup_service = self.container.get('setup_service')
                            perm_status = setup_service.check_permissions()
                            if perm_status['complete']:
                                st.success("✅ Permissions verified!")
                                st.cache_data.clear()
                                st.rerun()
                            else:
                                st.error(f"❌ {perm_status['message']}")
                        except AppError as e:
                            st.error(f"❌ Error checking permissions: {str(e)}")

                if st.session_state.setup_step == 4:
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("← Back", key="step4_back"):
                            st.session_state.setup_step = 3
                            st.rerun()
                    with col2:
                        if status['stage_4']['complete']:
                            if st.button(
                                "✅ Setup Complete!", key="step4_complete", width="stretch"):
                                st.session_state.setup_wizard_active = False
                                st.rerun()

        wizard_dialog()

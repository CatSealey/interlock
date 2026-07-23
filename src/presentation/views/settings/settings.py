"""Settings component for managing app configuration"""

import logging
from typing import Dict

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

# Page configurations with actual tabs as they appear in the app
PAGES_CONFIG = {
    "1_RBAC_Orchestration": {
        "label": "🔐 RBAC Orchestration",
        "tabs": [
            "🌳 Account Roles",
            "📦 Quick Start Templates",
            "🗄️ Database Roles",
            "🚀 Lifecycle Provisioning",
            "🔧 Role Mutation Studio",
            "📊 Reconciliation & Drift",
            "⚙️ Auto-Revoke & Guardrails",
        ]
    },
    "2_RLS_and_CLS_Planner": {
        "label": "📊 RLS & CLS Planner",
        "tabs": [
            "📋 Policy Builder",
            "🏷️ Column Tagging",
            "🔀 Role-to-Filter Mapping",
            "🧪 Dry-Run Testing",
        ]
    },
    "3_SoD_Workspace": {
        "label": "🚫 SoD Workspace",
        "tabs": [
            "⚠️ Conflict Rules",
            "🔍 Conflict Detection",
            "✋ Exception Management",
            "📊 Monitoring",
        ]
    },
    "4_Health_Checks": {
        "label": "🏥 Health Checks",
        "tabs": [
            "👻 Dormancy Sweeper",
            "👑 Privilege Footprint",
            "🎁 Future Grants",
            "🌐 Network Perimeter",
            "📈 Dashboard",
        ]
    },
    "5_User_Management": {
        "label": "👤 User Management",
        "tabs": [
            "✨ Provisioning",
            "🚪 Offboarding",
            "🔐 Authentication Policies",
            "🌐 Network Policies",
            "🔑 Credentials",
            "🤝 Partner Access",
        ]
    },
    "6_Auth_Network_Security": {
        "label": "🔒 Auth & Network Security",
        "tabs": [
            "🌐 Network Policies",
            "🔐 Authentication",
            "✅ Compliance",
            "📋 Audit",
        ]
    },
    "7_Monitoring": {
        "label": "📈 Monitoring",
        "tabs": [
            "📊 RBAC Drift",
            "⏱️ Task Monitoring",
            "🚨 Alert Monitoring",
            "📥 Data Ingestion",
            "📖 Access History",
            "🔑 Login History",
            "🔔 Notifications",
            "⚙️ Configuration",
            "📊 Dashboard",
        ]
    },
    "8_Integrations": {
        "label": "🔌 Integrations",
        "tabs": [
            "🔔 Notifications",
            "🛠️ Data Tools",
            "👥 Identity Providers",
            "🪝 Custom Webhooks",
            "🔐 Credentials",
            "🧪 Testing",
            "⚙️ Configuration",
        ]
    },
    "9_Data_Governance": {
        "label": "📊 Data Governance",
        "tabs": [
            "📚 Asset Catalog",
            "🔗 Lineage",
            "🏷️ Sensitivity Assessment",
            "📈 Quality Metrics",
        ]
    },
    "10_Migration_Studio": {
        "label": "🔄 Migration Studio",
        "tabs": [
            "📋 Assessment",
            "📥 Import & Normalize",
            "🧪 Plan & Dry-Run",
            "🚀 Staged Execution",
            "🧹 Cleanup",
            "✅ Post-Migration",
        ]
    },
    "11_Governance_Templates": {
        "label": "📚 Governance Templates",
        "tabs": [
            "📚 Template Library",
            "🏗️ Sector Guidance",
            "👁️ Access Review",
            "📖 Role Register",
            "📝 Change Requests",
            "✅ Approvals",
            "📄 Compliance Docs",
            "💡 Best Practices",
            "🎓 Training",
        ]
    },
    "12_Knowledge_Base": {
        "label": "📖 Knowledge Base",
        "tabs": [
            "📚 Browse Documentation",
            "🔍 Search",
            "🎓 Training",
            "ℹ️ About",
        ]
    },
}


class SettingsComponent(StreamlitComponent):
    """Component for managing app feature visibility"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self.settings_service = self.container.get('settings_service')

    def render(self) -> None:
        """Render the settings component"""
        st.caption("Select which pages and tabs to show in the app")

        # Quick actions
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✓ Show All", use_container_width=True, key="show_all"):
                self.settings_service.show_all_pages()
                st.rerun()
        with col2:
            if st.button("✗ Hide All", use_container_width=True, key="hide_all"):
                self.settings_service.hide_all_pages()
                st.rerun()

        st.divider()

        # Load all settings once for performance
        cache = self.settings_service._get_cache()

        # CSS to reduce spacing
        st.markdown("""
        <style>
        .stCheckbox {
            margin-bottom: -15px;
        }
        </style>
        """, unsafe_allow_html=True)

        # Track changes
        changes_made = False

        # Render compact list in app order (exclude Settings page itself)
        for page_id, config in PAGES_CONFIG.items():
            if page_id == "13_Settings":
                continue  # Skip Settings page itself

            page_label = config["label"]
            page_visible = cache.get(page_id, {}).get("visible", True)
            tabs = config.get("tabs", [])

            # Page checkbox - use session state for temp changes
            col_checkbox, col_label = st.columns([0.08, 9.92])
            with col_checkbox:
                new_page_visible = st.checkbox(
                    "P",
                    value=page_visible,
                    key=f"page_{page_id}",
                    label_visibility="collapsed",
                )
                if new_page_visible != page_visible:
                    changes_made = True

            with col_label:
                st.write(page_label)

            # Render tabs indented under page
            if tabs:
                for tab_name in tabs:
                    tab_visible = cache.get(page_id, {}).get("tabs", {}).get(tab_name, True)

                    col_indent, col_checkbox, col_label = st.columns([0.5, 0.08, 9.42])
                    with col_indent:
                        pass  # Indentation

                    with col_checkbox:
                        new_tab_visible = st.checkbox(
                            "T",
                            value=tab_visible,
                            key=f"tab_{page_id}_{tab_name}",
                            label_visibility="collapsed",
                        )
                        if new_tab_visible != tab_visible:
                            changes_made = True

                    with col_label:
                        st.caption(tab_name)

        st.divider()

        # Save button
        if st.button("💾 Save Settings", use_container_width=True, key="save_settings"):
            self._save_changes()
            st.rerun()

    def _save_changes(self) -> None:
        """Save all visibility changes to the database"""
        try:
            # Iterate through all pages and save their current state
            for page_id, config in PAGES_CONFIG.items():
                if page_id == "13_Settings":
                    continue

                # Save page visibility
                page_visible = st.session_state.get(f"page_{page_id}", True)
                self.settings_service.repository.set_page_visibility(page_id, page_visible)

                # Save tab visibility
                tabs = config.get("tabs", [])
                for tab_name in tabs:
                    tab_visible = st.session_state.get(f"tab_{page_id}_{tab_name}", True)
                    self.settings_service.repository.set_tab_visibility(page_id, tab_name, tab_visible)

            # Invalidate cache so fresh data loads
            self.settings_service._invalidate_cache()

            st.success("✅ Settings saved! Refresh the app to see changes.")
        except Exception as e:
            logger.error(f"Error saving settings: {str(e)}")
            st.error(f"❌ Error saving settings: {str(e)}")

"""Settings component for managing app configuration"""

import logging
from typing import Dict, Any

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
        """Render the settings component inside a batch form"""
        st.caption("Select which pages and tabs to show in the app")

        cache = self.settings_service._get_cache() or {}

        # Quick actions outside the form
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

        # Wrap in form to prevent script reruns on every individual checkbox click
        with st.form(key="visibility_settings_form", clear_on_submit=False):
            form_state: Dict[str, Any] = {}

            for page_id, config in PAGES_CONFIG.items():
                if page_id == "13_Settings":
                    continue

                page_label = config["label"]
                page_visible = cache.get(page_id, {}).get("visible", True)
                tabs = config.get("tabs", [])

                col_checkbox, col_label = st.columns([0.08, 9.92])
                with col_checkbox:
                    page_val = st.checkbox(
                        "P",
                        value=page_visible,
                        key=f"form_page_{page_id}",
                        label_visibility="collapsed"
                    )
                with col_label:
                    st.write(page_label)

                tabs_state = {}
                if tabs:
                    for tab_name in tabs:
                        tab_visible = cache.get(page_id, {}).get("tabs", {}).get(tab_name, True)

                        col_indent, col_checkbox, col_label = st.columns([0.5, 0.08, 9.42])
                        with col_checkbox:
                            tab_val = st.checkbox(
                                "T",
                                value=tab_visible,
                                key=f"form_tab_{page_id}_{tab_name}",
                                label_visibility="collapsed"
                            )
                        with col_label:
                            st.caption(tab_name)
                        
                        tabs_state[tab_name] = tab_val

                form_state[page_id] = {
                    "visible": page_val,
                    "tabs": tabs_state
                }

            st.divider()

            submitted = st.form_submit_button("💾 Save Settings", use_container_width=True)
            if submitted:
                self.settings_service.save_batch_settings(form_state)
                st.success("✅ Settings saved successfully!")
                st.rerun()

    def _save_changes_batch(self, updated_settings: Dict[str, Any]) -> None:
        """Batch save settings to DB in a single execution step"""
        try:
            # Pass the aggregated data structure to a batch update method
            if hasattr(self.settings_service, 'save_batch_settings'):
                self.settings_service.save_batch_settings(updated_settings)
            else:
                # Fallback repository bulk loop if batch service method not present yet
                self.settings_service.repository.save_batch(updated_settings)

            # Clear cache cleanly
            self.settings_service._invalidate_cache()

            if "_settings_service_cache" in st.session_state:
                del st.session_state["_settings_service_cache"]
            if "app_settings_service" in st.session_state:
                del st.session_state["app_settings_service"]

            st.success("✅ Settings saved successfully!")
        except Exception as e:
            logger.error(f"Error saving settings: {str(e)}")
            st.error(f"❌ Error saving settings: {str(e)}")

"""Database Role Governance Tab - Automated Standardized Access Control"""

import logging
import streamlit as st
from typing import List, Dict, Any, Optional
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.rbac.governance_models import GovLayer

logger = logging.getLogger(__name__)

class DatabaseRoleGovernanceTab(StreamlitComponent):
    """Component for managing automated database roles and standardized governance"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)
        self.repo = self.container.get("governance_repository")
        self.service = self.container.get("database_role_service")

    def render(self) -> None:
        """Render the Database Role Governance interface"""
        st.markdown("#### 🛡️ Database Role Governance")
        st.caption("Automate standardized database roles and access control inheritance across your data platform.")

        # Initialize Tables if requested
        if st.sidebar.button("🛠️ Initialize Governance Tables", help="Create the necessary control tables in INTERLOCK_DB if missing"):
            if self.repo.initialize_governance_tables():
                st.toast("✅ Governance tables initialized successfully.")
            else:
                st.error("❌ Failed to initialize governance tables.")

        tab_discovery, tab_matrix, tab_deployment = st.tabs([
            "🔍 Database Discovery", 
            "📈 Privilege Matrix", 
            "🚀 Standardized Deployment"
        ])

        with tab_discovery:
            self._render_discovery()

        with tab_matrix:
            self._render_matrix()

        with tab_deployment:
            self._render_deployment()

    def _render_discovery(self) -> None:
        """Render the database discovery and onboarding section"""
        st.markdown("##### 🔍 Managed vs Unmanaged Databases")
        st.info("Onboard databases into InterLock's automated governance lifecycle to enforce standardized roles.")

        col1, col2 = st.columns(2)
        
        managed = self.repo.get_managed_databases()
        unmanaged = self.repo.get_unmanaged_databases()

        with col1:
            st.markdown(f"**Managed Databases ({len(managed)})**")
            if not managed:
                st.caption("No databases are currently under management.")
            else:
                # Show status of each managed database
                st.markdown("**Database Status & Health**")
                repair_dbs = []
                with st.container(border=True):
                    for db in managed:
                        col_status, col_repair = st.columns([3, 1])

                        # Check if database has all required roles
                        try:
                            has_all_roles = self.service.verify_database_roles(db.database_name)
                            if has_all_roles:
                                status_icon = "✅"
                                status_text = "All roles present"
                            else:
                                status_icon = "⚠️"
                                status_text = "Missing roles - click repair"
                                repair_dbs.append(db.database_name)
                        except Exception as e:
                            status_icon = "❌"
                            status_text = "Error checking status"
                            logger.warning(f"Error verifying roles for {db.database_name}: {str(e)}")

                        with col_status:
                            st.caption(f"{status_icon} {db.database_name} — {status_text}")

                        with col_repair:
                            if st.button("🔧", key=f"repair_{db.database_name}", help="Repair/redeploy missing roles", use_container_width=True):
                                with st.spinner(f"Repairing {db.database_name}..."):
                                    if self.service.deploy_database_governance(db.database_name):
                                        st.success(f"Repaired {db.database_name}")
                                        st.rerun()
                                    else:
                                        st.error(f"Failed to repair {db.database_name}. Check logs.")

                st.divider()

                # Offboard section
                st.markdown("**Offboard Databases**")
                col_btn, col_all = st.columns([1, 1])

                # Update function for Select All
                def on_all_managed_change():
                    for db in managed:
                        st.session_state[f"check_off_{db.database_name}"] = st.session_state.all_managed

                with col_all:
                    st.checkbox("Select All", key="all_managed", on_change=on_all_managed_change)

                to_offboard = []
                with st.container(border=True):
                    for db in managed:
                        if st.checkbox(f"📦 {db.database_name}", key=f"check_off_{db.database_name}"):
                            to_offboard.append(db.database_name)

                with col_btn:
                    if st.button(f"❌ Offboard ({len(to_offboard)})", type="secondary", disabled=len(to_offboard)==0, use_container_width=True):
                        success_count = 0
                        for db_name in to_offboard:
                            if self.repo.update_managed_database(db_name, False):
                                success_count += 1
                                # Clear state on success
                                if f"check_off_{db_name}" in st.session_state:
                                    del st.session_state[f"check_off_{db_name}"]

                        if success_count > 0:
                            st.success(f"Offboarded {success_count} database(s)")
                            st.rerun()

        with col2:
            st.markdown(f"**Unmanaged Databases ({len(unmanaged)})**")
            if not unmanaged:
                st.caption("All available databases are currently managed.")
            else:
                # Top controls for Unmanaged
                col_btn, col_all = st.columns([1, 1])
                
                # Update function for Select All
                def on_all_unmanaged_change():
                    for db_name in unmanaged:
                        st.session_state[f"check_on_{db_name}"] = st.session_state.all_unmanaged

                with col_all:
                    st.checkbox("Select All", key="all_unmanaged", on_change=on_all_unmanaged_change)
                
                to_onboard = []
                with st.container(border=True):
                    for db_name in unmanaged:
                        if st.checkbox(f"⚪ {db_name}", key=f"check_on_{db_name}"):
                            to_onboard.append(db_name)
                
                with col_btn:
                    if st.button(f"➕ Onboard & Deploy ({len(to_onboard)})", type="primary", disabled=len(to_onboard)==0, use_container_width=True):
                        with st.spinner(f"Onboarding and deploying standardized roles to {len(to_onboard)} database(s)..."):
                            success_count = 0
                            failed_count = 0
                            for db_name in to_onboard:
                                # Step 1: Deploy standardized roles first
                                if self.service.deploy_database_governance(db_name):
                                    # Step 2: Only mark as managed if deployment succeeded
                                    if self.repo.update_managed_database(db_name, True):
                                        success_count += 1
                                        # Clear state on success
                                        if f"check_on_{db_name}" in st.session_state:
                                            del st.session_state[f"check_on_{db_name}"]
                                    else:
                                        failed_count += 1
                                        logger.warning(f"Deployed roles to {db_name} but failed to mark as managed")
                                else:
                                    failed_count += 1
                                    logger.warning(f"Failed to deploy standardized roles to {db_name}")

                        if success_count > 0 and failed_count == 0:
                            st.success(f"Successfully onboarded and deployed {success_count} database(s) with standardized roles")
                            st.rerun()
                        elif success_count > 0:
                            st.warning(f"Onboarded and deployed {success_count} database(s), but {failed_count} failed. Check logs for details.")
                            st.rerun()
                        else:
                            st.error(f"Failed to onboard and deploy {failed_count} database(s). Check logs for details.")

    def _render_matrix(self) -> None:
        """Render the privilege and hierarchy visualization"""
        st.markdown("##### 📊 Standardization Blueprint")
        st.caption("These mappings define exactly which privileges are granted to each standardized role level.")

        privileges = self.repo.get_privilege_matrix()
        if not privileges:
            st.warning("No privilege mappings found. Please initialize the control tables.")
            return

        # Simple data view
        data = []
        for p in privileges:
            data.append({
                "Layer": p.layer.value,
                "Level": p.access_level,
                "Type": p.privilege_type.value,
                "Privilege": p.privilege,
                "Object": p.child_object_type or "SELF"
            })
        st.table(data)

        st.divider()
        st.markdown("##### ⛓️ Inheritance Hierarchy")
        hierarchy = self.repo.get_access_hierarchy()
        if hierarchy:
            h_data = []
            for h in hierarchy:
                h_data.append({
                    "Child layer": h.layer.value,
                    "Child Level": h.access_level,
                    "Parent Layer": h.parent_layer,
                    "Parent Level": h.parent_access_level or "PLATFORM"
                })
            st.table(h_data)

    def _render_deployment(self) -> None:
        """Render the DDL generation and enforcement interface"""
        st.markdown("##### 🚀 Standardized Deployment Plan")
        
        managed = self.repo.get_managed_databases()
        if not managed:
            st.info("No databases are currently under management. Go to 'Database Discovery' to onboard them.")
            return

        target_db = st.selectbox("Select Target Database", [d.database_name for d in managed])
        
        if target_db:
            plan = self.service.calculate_deployment_plan(target_db)
            
            with st.expander("📋 View Generated DDL Plan", expanded=True):
                if plan:
                    st.code("\n".join(plan), language="sql")
                else:
                    st.info("No DDL required or plan is empty.")

            col1, col2 = st.columns([1, 4])
            with col1:
                if plan and st.button("🔥 Execute Deployment", type="primary"):
                    with st.spinner(f"Enforcing governance on {target_db}..."):
                        if self.service.deploy_database_governance(target_db):
                            st.success(f"Successfully deployed standardized roles to {target_db}")
                        else:
                            st.error(f"Deployment failed for {target_db}. Check logs.")

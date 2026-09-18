"""Home page component"""

import logging
import streamlit as st
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class HomeComponent(StreamlitComponent):
    """Component for home page"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.repo = self.container.get("governance_repository")

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("## 🏠 Welcome")

        # Governance Tables Status Section
        st.markdown("### 🛡️ Governance Tables Status")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("🔍 Check Governance Status", width="stretch", use_container_width=True):
                self._show_governance_status()

        with col2:
            if st.button(
                "🛠️ Initialize Governance Tables",
                width="stretch", use_container_width=True):
                self._initialize_governance()

        with col3:
            if st.button("📊 View Control Tables", width="stretch", use_container_width=True):
                self._show_control_tables()

    def _show_governance_status(self) -> None:
        """Display governance tables status"""
        try:
            st.markdown("#### Checking Governance Tables...")

            with st.spinner("Fetching status..."):
                client = getattr(self.repo, 'client', None)
                if not client:
                    st.error("No database client available")
                    return
                # Naming and SQL come from the repository's configured provider
                schema = self.repo.schema_config
                dialect = self.repo.dialect

                # Check ACCESS_HIERARCHY
                sql, params = dialect.count_rows(schema.table("DB_ACCESS_HIERARCHY"))
                cursor, err = client.execute(sql, params)
                ah_count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        ah_count = row.get('CNT') or row.get('cnt') or 0

                # Check ROLE_PERMISSIONS
                sql, params = dialect.count_rows(schema.table("DB_ROLE_PERMISSIONS"))
                cursor, err = client.execute(sql, params)
                rp_count = 0
                if cursor and not err:
                    row = cursor.fetchone()
                    if row:
                        rp_count = row.get('CNT') or row.get('cnt') or 0

                col1, col2 = st.columns(2)

                with col1:
                    status = "✅" if ah_count >= 15 else "⚠️"
                    st.metric("ACCESS_HIERARCHY", ah_count, f"{status} Rows (Reference)")

                with col2:
                    status = "✅" if rp_count > 0 else "⚠️"
                    st.metric("ROLE_PERMISSIONS", rp_count, f"{status} Rows (Configured)")

                # Status summary
                if ah_count >= 15 and rp_count > 0:
                    st.success("✅ Governance tables are properly initialized!")
                elif ah_count > 0 and rp_count > 0:
                    st.warning(
                        f"⚠️ Tables exist but may be incomplete:\n"
                        f"ACCESS_HIERARCHY: {ah_count} (expected 15)\n"
                        f"ROLE_PERMISSIONS: {rp_count} configured")
                else:
                    st.error(
                        "❌ Governance tables not properly initialized. " \
                        "Click 'Initialize Governance Tables' button below.")

        except AppError as e:
            st.error(f"Error checking governance status: {str(e)}")

    def _initialize_governance(self) -> None:
        """Initialize governance tables"""
        try:
            with st.spinner("Initializing governance tables..."):
                if self.repo.initialize_governance_tables():
                    st.success("✅ Governance tables initialized successfully!")
                    st.balloons()
                else:
                    st.error("❌ Failed to initialize governance tables")
        except AppError as e:
            st.error(f"Error initializing governance tables: {str(e)}")

    def _show_control_tables(self) -> None:
        """Display control table contents"""
        try:
            client = getattr(self.repo, 'client', None)
            schema = self.repo.schema_config
            dialect = self.repo.dialect
            if not client:
                st.error("No database client available")
                return

            tab1, tab2 = st.tabs(["ACCESS_HIERARCHY", "ROLE_PERMISSIONS"])

            with tab1:
                st.subheader("ACCESS_HIERARCHY")
                sql, params = dialect.select_rows(
                    schema.table("DB_ACCESS_HIERARCHY"), order_by=("LAYER", "ACCESS_LEVEL"))
                cursor, err = client.execute(sql, params)
                if not err and cursor:
                    rows = cursor.fetchall()
                    if rows:
                        st.dataframe(rows, use_container_width=True)
                    else:
                        st.info("No data in ACCESS_HIERARCHY")
                else:
                    st.error(f"Error fetching data: {err}")

            with tab2:
                st.subheader("ROLE_PERMISSIONS (User-Configured)")
                sql, params = dialect.select_rows(
                    schema.table("DB_ROLE_PERMISSIONS"),
                    where={"IS_ACTIVE": True}, order_by="ROLE_ID")
                cursor, err = client.execute(sql, params)
                if not err and cursor:
                    rows = cursor.fetchall()
                    if rows:
                        st.dataframe(rows, use_container_width=True)
                    else:
                        st.info("No custom permissions configured yet")
                else:
                    st.error(f"Error fetching data: {err}")

        except AppError as e:
            st.error(f"Error displaying control tables: {str(e)}")

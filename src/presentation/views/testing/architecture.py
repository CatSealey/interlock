"""Architecture Status tab component for Testing Dashboard"""

import logging
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ArchitectureTab(StreamlitComponent):
    """Component for viewing architecture and service registration"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Architecture Status tab"""
        st.markdown("#### Architecture & Services")

        st.markdown("""
        View the InterLock architecture and service registration status.
        Shows which domain services are registered and available in the container.
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📦 Service Registration")
            if st.button("Refresh Services", key="refresh_services_btn", width="stretch"):
                st.rerun()

        with col2:
            st.markdown("### 🏗️ Container Status")
            st.metric("Container Type", "ApplicationContainer", help="Dependency injection container")

        st.divider()

        self._render_services_status()
        st.divider()
        self._render_architecture_diagram()

    def _render_services_status(self) -> None:
        """Render status of all registered services"""
        st.markdown("#### Registered Services")

        services_to_check = [
            ("rbac_service", "RBAC Service"),
            ("rls_service", "RLS Service"),
            ("sod_service", "SoD Service"),
            ("user_service", "User Service"),
            ("health_check_service", "Health Check Service"),
            ("setup_service", "Setup Service"),
            ("audit_service", "Audit Service"),
            ("monitoring_service", "Monitoring Service"),
            ("notification_service", "Notification Service"),
            ("integration_service", "Integration Service"),
            ("governance_service", "Governance Service"),
        ]

        service_statuses: List[Dict[str, Any]] = []

        for service_key, service_name in services_to_check:
            try:
                service = self.container.get(service_key)
                is_available = service is not None
                status = "✅ Registered" if is_available else "❌ Not Found"
                service_type = service.__class__.__name__ if service else "N/A"
            except Exception as e:
                is_available = False
                status = "❌ Error"
                service_type = str(type(e).__name__)

            service_statuses.append({
                "Service": service_name,
                "Status": status,
                "Type": service_type,
            })

        df_services = pd.DataFrame(service_statuses)
        st.dataframe(df_services, width="stretch", hide_index=True)  

        # Summary stats
        available_count = sum(1 for s in service_statuses if "✅" in s["Status"])
        total_count = len(service_statuses)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Available Services", f"{available_count}/{total_count}")

        with col2:
            st.metric("Registration Rate", f"{(available_count/total_count*100):.0f}%")

    def _render_architecture_diagram(self) -> None:
        """Render architecture diagram"""
        st.markdown("#### Architecture Overview")

        st.markdown("""
        ### Layered Architecture

        **Presentation Layer**
        - Streamlit Pages (0_Home, 1_RBAC_Orchestration, etc.)
        - Reusable Components (StreamlitComponent base class)
        - UI Components for each feature

        **Application Layer**
        - ApplicationContainer (Dependency Injection)
        - Service factories and configuration

        **Domain Layer**
        - Domain Services (RBAC, RLS, SoD, User Management)
        - Business Logic and Validation
        - Domain Models and DTOs

        **Infrastructure Layer**
        - Repository Implementations
        - Snowflake SQL Execution
        - Mock Repository for testing
        - Logging and Monitoring

        ### Service Dependencies

        ```
        StreamlitComponent (Abstract)
          ├── ContainerProtocol (Dependency Injection)
          │   ├── rbac_service
          │   ├── rls_service
          │   ├── sod_service
          │   └── ... (9 more services)
          └── Subclasses implement render()
        ```
        """)

        st.info("""
        **Key Principles:**
        - 🏗️ Layered architecture for separation of concerns
        - 🔌 Dependency injection via ContainerProtocol
        - 📦 Reusable components across pages
        - 🧪 Mock repositories for testing without Snowflake
        - ✅ Full type safety with Python type hints
        """)


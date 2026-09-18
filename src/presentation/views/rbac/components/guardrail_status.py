"""Guardrail Status component for auto-revoke protection"""

import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.infrastructure.provider_config import provider_display_name

PROVIDER_NAME = provider_display_name()

class GuardrailStatus(RBACComponent):
    """Component for displaying the status of the protection daemon"""

    def render(self, enabled: bool) -> None:
        """Render UI based on enabled state"""
        if enabled:
            st.warning(
                """
                ⚠️ **AUTONOMOUS MODE ACTIVE**
                
                InterLock is now authorized to perform self-healing operations.
                - Rogue roles will be **DELETED**.
                - Rogue grants will be **REVOKED**.
                - System-protected roles are **EXCLUDED**.
                """
            )
        else:
            st.info("ℹ️ Autonomous protection is currently **inactive**. Manual remediation is required for any detected drift.")
            
            with st.expander("How does it work?"):
                st.markdown(f"""
                The protection daemon runs a continuous comparison loop:
                1. **Scan**: Retrieves all roles and grants from {PROVIDER_NAME}.
                2. **Analyze**: Compares local state against the InterLock control table.
                3. **Isolate**: Identifies 'Rogue' objects (those in {PROVIDER_NAME} but not in the control table).
                4. **Remediate**: Automatically drops rogue roles and revokes unauthorized grants.
                5. **Protect**: Never touches 'System Protected' roles (ACCOUNTADMIN, etc).
                """)

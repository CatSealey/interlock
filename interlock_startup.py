"""
InterLock startup module for Streamlit Cloud deployment.

This handles:
1. Auto-initialization of Snowflake infrastructure
2. Health checks
3. Configuration validation
4. Multi-client support tracking

Call this at the very top of interlock.py before anything else.
"""

import streamlit as st
import logging
from src.infrastructure.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.initialization import AutoInitializer

logger = logging.getLogger(__name__)


def check_credentials_configured() -> bool:
    """Check if Snowflake credentials are configured."""
    client = SnowflakeClient()
    configured = client.is_configured()

    if not configured:
        missing = client.get_missing_credentials()
        st.error(
            f"""
        ❌ **Snowflake credentials not configured**

        InterLock requires the following Streamlit secrets to be set:

        **If using Streamlit Cloud:**
        1. Go to your app settings on streamlit.io
        2. Click "Secrets" in the sidebar
        3. Add these secrets:
        ```
        [snowflake]
        account = "xy12345.us-east-1"
        user = "your_username"
        password = "your_password"
        warehouse = "COMPUTE_WH"
        role = "GOVERNANCE_ADMIN"
        ```

        **If running locally:**
        1. Create `.streamlit/secrets.toml`:
        ```
        [snowflake]
        account = "xy12345.us-east-1"
        user = "your_username"
        password = "your_password"
        ```

        Missing: {', '.join(missing)}
        """
        )
        return False

    return True


def initialize_database() -> bool:
    """Initialize the database automatically if needed."""
    if "db_initialized" in st.session_state:
        return st.session_state.db_initialized

    client = SnowflakeClient()

    # Test connection
    success, message = client.test_connection()
    if not success:
        st.error(
            f"""
        ❌ **Cannot connect to Snowflake**

        {message}

        **Troubleshooting:**
        - Verify account identifier (e.g., xy12345.us-east-1)
        - Verify username and password
        - Check network connectivity
        - Verify user has CREATE DATABASE privilege
        """
        )
        return False

    # Auto-initialize if needed
    initializer = AutoInitializer(client)
    success, message = initializer.initialize()

    if not success:
        st.error(
            f"""
        ❌ **Database initialization failed**

        {message}

        This usually means:
        - Your Snowflake user lacks CREATE DATABASE privilege
        - Network connectivity issue
        - Quota limit reached

        Contact your Snowflake administrator.
        """
        )
        return False

    st.session_state.db_initialized = True
    return True


def startup():
    """Run all startup checks. Call this at the top of interlock.py"""

    # Check 1: Credentials configured
    if not check_credentials_configured():
        st.stop()

    # Check 2: Auto-initialize database
    if not initialize_database():
        st.stop()

    # All checks passed - app is ready
    logger.info("✅ InterLock startup complete - app is ready")
    st.session_state.app_ready = True

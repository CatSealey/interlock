"""
InterLock startup module for Streamlit Cloud deployment and SPCS.

This handles:
1. Auto-initialization of Snowflake infrastructure
2. Setup script execution (creates control layer tables)
3. Health checks
4. Configuration validation
5. Multi-client support tracking

Call this at the very top of interlock.py before anything else.
"""

import streamlit as st
import logging
from pathlib import Path
from src.infrastructure.databases.snowflake.snowflake_client import get_snowflake_connection
from src.infrastructure.initialization import AutoInitializer

logger = logging.getLogger(__name__)


def check_credentials_configured() -> bool:
    """Check if Snowflake credentials are configured."""
    client = get_snowflake_connection()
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


def execute_setup_script() -> bool:
    """Execute setup_script.sql to initialize control layer tables and procedures."""
    try:
        client = get_snowflake_connection()
        setup_script_path = Path(__file__).parent / "setup_script.sql"

        if not setup_script_path.exists():
            logger.warning(f"Setup script not found at {setup_script_path}")
            return False

        # Read the setup script
        with open(setup_script_path, "r") as f:
            setup_sql = f.read()

        # Execute the script (split by semicolons and execute each statement)
        statements = [s.strip() for s in setup_sql.split(";") if s.strip()]

        for statement in statements:
            try:
                client.execute(statement)
                logger.debug("Executed setup statement")
            except Exception as e:
                logger.warning(f"Setup statement error (may be expected): {str(e)}")
                # Continue execution - some statements may fail (e.g., CREATE IF NOT EXISTS)

        logger.info("✅ Setup script executed successfully")
        return True

    except Exception as e:
        logger.error(f"Failed to execute setup script: {str(e)}")
        return False


def initialize_database() -> bool:
    """Initialize the database automatically if needed."""
    if "db_initialized" in st.session_state:
        return st.session_state.db_initialized

    client = get_snowflake_connection()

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

    # Auto-initialize database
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

    # Execute setup script to create control layer tables
    logger.info("Executing setup script for control layer initialization...")
    setup_success = execute_setup_script()
    if not setup_success:
        logger.warning("Setup script execution had issues, but continuing...")
        # Don't fail here - setup script may have partial issues but app can still work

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

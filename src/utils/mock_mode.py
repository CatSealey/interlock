"""Mock mode utilities for testing without Snowflake"""

import os


def is_mock_mode_enabled() -> bool:
    """Check if mock mode is enabled via MOCK_SNOWFLAKE env var"""
    return os.getenv('MOCK_SNOWFLAKE', '').lower() == 'true'


def get_session_or_mock():
    """
    Get Snowflake session or None if in mock mode.

    Returns None when:
    - MOCK_SNOWFLAKE=true (intentional testing mode)
    - No session available (development)

    In both cases, the application works with mock repositories.
    """
    mock_mode = is_mock_mode_enabled()
    return None if mock_mode else None  # Both cases return None, app works with container

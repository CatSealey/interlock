"""Environment detection for local development vs deployed apps."""

import os
from enum import Enum
from functools import lru_cache
from typing import Optional, Tuple, Type

try:
    from snowflake.snowpark.context import get_active_session
except ImportError:  # pragma: no cover - depends on the runtime
    get_active_session = None

try:
    from snowflake.snowpark.exceptions import SnowparkClientException
except ImportError:  # pragma: no cover - depends on the runtime
    SnowparkClientException = None


def _snowpark_errors() -> Tuple[Type[BaseException], ...]:
    """Snowpark's client exception, when snowpark is installed.

    Snowpark is optional: absent in a plain Streamlit or local run, present in
    a Snowflake Native App. Resolving the type here keeps the handler below
    specific without making the dependency mandatory.
    """
    if SnowparkClientException is None:
        return ()
    return (SnowparkClientException,)


_SNOWPARK_ERRORS = _snowpark_errors()


class Environment(Enum):
    """Supported environments."""
    LOCAL_DEV = "local-dev"
    DEV = "dev"
    PROD = "prod"


class EnvironmentDetector:
    """Detects current environment and provides environment information."""

    def __init__(self):
        """Initialize the component."""
        self._env_cache: Optional[Environment] = None
        self._connection_cache: Optional[str] = None
        self._app_name_cache: Optional[str] = None

    def get_environment(self) -> Environment:
        """
        Detect current environment.

        Returns:
            Environment enum indicating: local-dev, dev, or prod
        """
        if self._env_cache:
            return self._env_cache

        # Check if running as Snowflake Native App
        if get_active_session is None:
            self._env_cache = Environment.LOCAL_DEV
            return self._env_cache

        try:
            session = get_active_session()

            if session:
                # Running as Native App - check app name
                result = session.sql("SELECT CURRENT_DATABASE() as db").collect()
                if result:
                    db_value = result[0]['DB']
                    db_name = str(db_value).upper()
                    self._app_name_cache = db_name

                    if db_name == "INTERLOCK":
                        self._env_cache = Environment.PROD
                    elif db_name == "INTERLOCK_DEV":
                        self._env_cache = Environment.DEV
        except (ImportError, *_SNOWPARK_ERRORS, KeyError, IndexError, TypeError):
            # ImportError: snowpark absent (plain Streamlit / local run).
            # SnowparkClientException: no active session, i.e. not a Native App.
            # The rest: an unexpected shape from the CURRENT_DATABASE() row.
            # Not running as Native App or couldn't detect from session
            pass

        # Default to local development if not detected as Native App
        if not self._env_cache:
            self._env_cache = Environment.LOCAL_DEV

        return self._env_cache

    def get_display_name(self) -> str:
        """
        Get user-friendly environment name with connection info.

        Returns:
            String like "📍 Development (personal-testing)" or "🧪 Dev Snowflake" or "🚀 Production"
        """
        env = self.get_environment()

        if env == Environment.LOCAL_DEV:
            connection = self.get_connection_name()
            return f"Development ({connection})"
        elif env == Environment.DEV:
            return "Dev Environment (INTERLOCK_DEV)"
        elif env == Environment.PROD:
            return "Production (INTERLOCK)"

        return "Unknown Environment"

    def get_connection_name(self) -> str:
        """
        Get the Snowflake connection name being used.

        Returns:
            Connection name (e.g., 'personal-testing', 'dev-interlock', 'prod-interlock')
        """
        if self._connection_cache:
            return self._connection_cache

        # In local dev, check environment variable or default
        connection = os.getenv("SNOWFLAKE_CONNECTION", "personal-testing")
        self._connection_cache = connection
        return connection

    def get_app_name(self) -> Optional[str]:
        """
        Get the Snowflake Native App name (only if deployed).

        Returns:
            App name if running as Native App, None if local dev
        """
        if self._app_name_cache:
            return self._app_name_cache

        env = self.get_environment()
        if env == Environment.LOCAL_DEV:
            return None
        elif env == Environment.DEV:
            return "INTERLOCK_DEV"
        elif env == Environment.PROD:
            return "INTERLOCK"

        return None

    def is_local_dev(self) -> bool:
        """Check if running in local development mode."""
        return self.get_environment() == Environment.LOCAL_DEV

    def is_dev(self) -> bool:
        """Check if running in dev environment."""
        return self.get_environment() == Environment.DEV

    def is_prod(self) -> bool:
        """Check if running in production environment."""
        return self.get_environment() == Environment.PROD

    def should_show_testing_dashboard(self) -> bool:
        """
        Determine if Testing Dashboard should be visible.

        Returns:
            True only for local development
        """
        return self.is_local_dev()


@lru_cache(maxsize=1)
def get_environment_detector() -> EnvironmentDetector:
    """Get the cached environment detector instance."""
    return EnvironmentDetector()

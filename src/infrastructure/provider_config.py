"""Single source of truth for database provider selection."""

from __future__ import annotations

import os

DEFAULT_DATABASE_PROVIDER = "snowflake"
PROVIDER_ENV_VAR = "DATABASE_PROVIDER"

#: How each provider should be named in user-facing text.
PROVIDER_DISPLAY_NAMES = {
    "snowflake": "Snowflake",
    "databricks": "Databricks",
}


def provider_display_name(provider: str | None = None) -> str:
    """Human-readable name of the active provider, for UI copy and messages."""
    name = resolve_provider(provider)
    return PROVIDER_DISPLAY_NAMES.get(name, name.title())


def resolve_provider(provider: str | None = None) -> str:
    """Resolve the active database provider.

    Precedence: explicit argument, then the DATABASE_PROVIDER environment
    variable, then the default provider.
    """
    return (provider or os.getenv(PROVIDER_ENV_VAR) or DEFAULT_DATABASE_PROVIDER).strip().lower()

"""User management API router package.

Re-exports the assembled router so external code can keep using
``src.api.v1.user`` without knowing it's a package internally split
across multiple modules (credentials, offboarding, partners, etc.).
"""

from src.api.v1.user.router import router

__all__ = ["router"]

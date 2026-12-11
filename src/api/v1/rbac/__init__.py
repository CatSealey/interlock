"""RBAC API router package.

Re-exports the assembled router (and the handful of functions imported
directly by tests) so external code can keep using ``src.api.v1.rbac``
without knowing it's a package internally split across multiple modules.
"""

from src.api.v1.rbac.router import get_reconciliation_drift, get_role_details, router

__all__ = ["router", "get_reconciliation_drift", "get_role_details"]

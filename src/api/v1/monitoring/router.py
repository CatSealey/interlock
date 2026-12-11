"""Monitoring API router composition.

Mirrors the Auth/Network Security router's sub-router composition pattern:
this module stays slim and simply aggregates the per-tab routers, each of
which owns its own path prefix and request/response models.
"""

from fastapi import APIRouter

from src.api.v1.monitoring import access_history as _access_history
from src.api.v1.monitoring import alerts as _alerts
from src.api.v1.monitoring import config as _config
from src.api.v1.monitoring import ingestion as _ingestion
from src.api.v1.monitoring import login_history as _login_history
from src.api.v1.monitoring import notifications as _notifications
from src.api.v1.monitoring import rbac_drift as _rbac_drift
from src.api.v1.monitoring import tasks as _tasks
from src.api.v1.monitoring import trust_center as _trust_center

router = APIRouter()

router.include_router(_rbac_drift.router)
router.include_router(_tasks.router)
router.include_router(_alerts.router)
router.include_router(_ingestion.router)
router.include_router(_trust_center.router)
router.include_router(_access_history.router)
router.include_router(_login_history.router)
router.include_router(_notifications.router)
router.include_router(_config.router)

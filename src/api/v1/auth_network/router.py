"""Auth/Network Security API router composition.

Mirrors the RBAC router's sub-router composition pattern: this module stays
slim and simply aggregates the per-capability routers, each of which owns its
own path prefix and request/response models.
"""

from fastapi import APIRouter

from src.api.v1.auth_network import audit as _audit
from src.api.v1.auth_network import auth_policies as _auth_policies
from src.api.v1.auth_network import compliance as _compliance
from src.api.v1.auth_network import identities as _identities
from src.api.v1.auth_network import network_explorer as _network_explorer
from src.api.v1.auth_network import network_policies as _network_policies
from src.api.v1.auth_network import service_principals as _service_principals
from src.api.v1.auth_network import sessions as _sessions

router = APIRouter()

router.include_router(_auth_policies.router)
router.include_router(_network_policies.router)
router.include_router(_identities.router)
router.include_router(_network_explorer.router)
router.include_router(_compliance.router)
router.include_router(_audit.router)
router.include_router(_service_principals.router)
router.include_router(_sessions.router)

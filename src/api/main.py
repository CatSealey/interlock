"""FastAPI application factory and configuration"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from src.api.container import get_container
from src.api.error_handlers import register_exception_handlers
from src.api.middleware import add_cache_headers, surface_expired_session
from src.api.v1 import (
    auth_network,
    cls,
    data_governance,
    governance,
    health_checks,
    integrations,
    knowledge_base,
    migration,
    monitoring,
    rbac,
    rls,
    settings,
    setup,
    sod,
    templates,
    user,
)
from src.api.v1.user import (
    credentials as user_credentials,
)
from src.api.v1.user import (
    offboarding as user_offboarding,
)
from src.api.v1.user import (
    partners as user_partners,
)
from src.api.v1.user import (
    provisioning as user_provisioning,
)
from src.api.v1.user import (
    role_assignment as user_role_assignment,
)
from src.api.v1.user import (
    service_accounts,
)
from src.domain.settings.rename_map import PAGE_RENAMES, TAB_RENAMES

# ============================================================================
# APP FACTORY
# ============================================================================

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Lifespan context manager for startup/shutdown"""
    # Startup: carry existing page/tab visibility settings forward onto any
    # renamed ids before anything reads them, so a rename never silently
    # resets a saved preference back to the default.
    container = get_container()
    container.settings_repository.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES)
    yield
    # Shutdown
    if container.database_client:
        container.database_client.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""

    application = FastAPI(
        title="InterLock",
        description="FastAPI backend for RBAC and governance management",
        version="1.0.0",
        lifespan=lifespan,
    )

    # ========================================================================
    # MIDDLEWARE
    # ========================================================================
    # Added innermost-first: the session check wraps the cache headers, so an
    # expired-session 401 replaces the response without inheriting them.
    application.middleware("http")(add_cache_headers)
    application.middleware("http")(surface_expired_session)

    # ========================================================================
    # ERROR BOUNDARY
    # ========================================================================
    # Registered after the middleware above and before CORS: the catch-all it
    # installs must wrap them (so their exceptions are shaped too) while itself
    # sitting inside CORSMiddleware, or error responses reach the SPA without
    # CORS headers and surface as opaque network failures.
    register_exception_handlers(application)

    # ========================================================================
    # CORS CONFIGURATION
    # ========================================================================
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        # X-Has-More (pagination) is otherwise invisible to browser JS on a
        # cross-origin response -- browsers hide all but a small default
        # allowlist of response headers unless explicitly exposed.
        expose_headers=["X-Has-More"],
    )

    # ========================================================================
    # INCLUDE ROUTERS
    # ========================================================================
    application.include_router(setup.router)
    application.include_router(rbac.router)
    application.include_router(rls.router)
    application.include_router(cls.router)
    application.include_router(governance.router)
    application.include_router(sod.router)
    application.include_router(user.router)
    application.include_router(user_provisioning.router)
    application.include_router(user_role_assignment.router)
    application.include_router(user_offboarding.router)
    application.include_router(user_credentials.router)
    application.include_router(user_partners.router)
    application.include_router(service_accounts.router)
    application.include_router(integrations.router)
    application.include_router(auth_network.router)
    application.include_router(monitoring.router)
    application.include_router(health_checks.router)
    application.include_router(data_governance.router)
    application.include_router(migration.router)
    application.include_router(templates.router)
    application.include_router(settings.router)
    application.include_router(knowledge_base.router)

    # HEALTH CHECK ENDPOINT
    # ========================================================================
    @application.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "ok", "service": "snowflake-security-api"}

    # ========================================================================
    # OpenAPI DOCS
    # ========================================================================
    # Available at /docs (Swagger UI) and /redoc (ReDoc)

    _mount_frontend(application)

    return application


# Paths the SPA fallback must never answer, so API typos 404 as JSON instead
# of returning index.html.
_NON_SPA_PREFIXES = ("api/", "docs", "redoc", "openapi.json", "health")


def _frontend_dist() -> Path:
    """Locate the built React app (override with FRONTEND_DIST)."""
    configured = os.getenv("FRONTEND_DIST")
    if configured:
        return Path(configured)
    return Path(__file__).resolve().parents[2] / "frontend" / "dist"


def _mount_frontend(application: FastAPI) -> None:
    """Serve the built React SPA from the same origin as the API.

    A no-op when no build exists (local development uses the Vite dev server),
    so the API keeps working on its own.
    """
    dist = _frontend_dist().resolve()
    index = dist / "index.html"
    if not index.is_file():
        return

    @application.get("/{spa_path:path}", include_in_schema=False)
    async def serve_spa(spa_path: str):
        """Serve a built asset if it exists, otherwise index.html for client-side routes."""
        if spa_path.startswith(_NON_SPA_PREFIXES):
            raise HTTPException(status_code=404)
        candidate = (dist / spa_path).resolve()
        if spa_path and candidate.is_file() and candidate.is_relative_to(dist):
            return FileResponse(candidate)
        return FileResponse(index)


# Create the app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["src"],
    )

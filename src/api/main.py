"""FastAPI application factory and configuration"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.error_handlers import register_exception_handlers
from src.api.middleware import add_cache_headers, surface_expired_session

from src.api.v1 import (
    setup, rbac, rls, cls, governance, sod, user, integrations,
    auth_network, monitoring, health_checks,
    data_governance, migration, templates, settings,
)
from src.api.v1.user import (
    provisioning as user_provisioning,
    role_assignment as user_role_assignment,
    offboarding as user_offboarding,
    credentials as user_credentials,
    partners as user_partners,
    service_accounts,
)
from src.api.container import get_container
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

    return application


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

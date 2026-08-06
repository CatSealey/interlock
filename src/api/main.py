"""FastAPI application factory and configuration"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.api.v1 import (
    setup, rbac, rls, sod, user, integrations, 
    auth_network, monitoring, health_checks, 
    data_governance, migration, templates, settings,
    user_provisioning, user_role_assignment, user_offboarding,
    user_credentials, user_partners, service_accounts
)
from src.api.container import get_container


# ============================================================================
# APP FACTORY
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown"""
    # Startup
    yield
    # Shutdown
    container = get_container()
    if container.database_client:
        container.database_client.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""

    app = FastAPI(
        title="InterLock",
        description="FastAPI backend for RBAC and governance management",
        version="1.0.0",
        lifespan=lifespan,
    )

    # ========================================================================
    # PERFORMANCE MIDDLEWARE
    # ========================================================================
    @app.middleware("http")
    async def add_cache_headers(request: Request, call_next):
        response = await call_next(request)
        # Add basic cache-control for GET requests to reduce client-side refetching
        if request.method == "GET" and response.status_code == 200:
            if not response.headers.get("Cache-Control"):
                response.headers["Cache-Control"] = "public, max-age=60"
        return response

    # ========================================================================
    # CORS CONFIGURATION
    # ========================================================================
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ========================================================================
    # INCLUDE ROUTERS
    # ========================================================================
    app.include_router(setup.router)
    app.include_router(rbac.router)
    app.include_router(rls.router)
    app.include_router(sod.router)
    app.include_router(user.router)
    app.include_router(user_provisioning.router)
    app.include_router(user_role_assignment.router)
    app.include_router(user_offboarding.router)
    app.include_router(user_credentials.router)
    app.include_router(user_partners.router)
    app.include_router(service_accounts.router)
    app.include_router(integrations.router)
    app.include_router(auth_network.router)
    app.include_router(monitoring.router)
    app.include_router(health_checks.router)
    app.include_router(data_governance.router)
    app.include_router(migration.router)
    app.include_router(templates.router)
    app.include_router(settings.router)

    # HEALTH CHECK ENDPOINT
    # ========================================================================
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "ok", "service": "snowflake-security-api"}

    # ========================================================================
    # OpenAPI DOCS
    # ========================================================================
    # Available at /docs (Swagger UI) and /redoc (ReDoc)

    return app


# Create the app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


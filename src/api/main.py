"""FastAPI application factory and configuration"""

from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.api.v1 import setup, rbac
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient
from src.infrastructure.snowflake_gateway.setup_service import SetupService
from src.infrastructure.rbac_repository import RoleRepositoryImpl, RoleBindingRepositoryImpl
from src.infrastructure.governance_repository import GovernanceRepositoryImpl
from src.domain.rbac.services import RBACService
from src.domain.rbac.role_grants_service import RoleGrantsService
from src.domain.rbac.offboarding import OffboardingService
from src.domain.rbac.template_service import TemplateService
from src.domain.rbac.reconciliation import ReconciliationService
from src.domain.rbac.remediation_service import RemediationService
from src.domain.rbac.validators import RBACValidator
from src.domain.rbac.database_role_governance_service import DatabaseRoleGovernanceService
from src.domain.rbac.auto_revoke_service import AutoRevokeService
from src.domain.rbac.guardrail_service import GuardrailService
from src.domain.rbac.hierarchy_visualization import HierarchyVisualizationService
from src.infrastructure.persistence.api_audit_logger import APIAuditLogger
from src.infrastructure.snowflake_gateway.rbac_execution_gateway import SnowflakeRBACExecutor


# ============================================================================
# DEPENDENCY INJECTION & CONTAINER SETUP
# ============================================================================

class ServiceContainer:
    """Dependency injection container for API services"""

    def __init__(self):
        self.snowflake_client = SnowflakeClient()
        self.setup_service = SetupService(self.snowflake_client)
        self.role_repository = RoleRepositoryImpl(self.snowflake_client)
        self.binding_repository = RoleBindingRepositoryImpl(self.snowflake_client)
        self.governance_repository = GovernanceRepositoryImpl(self.snowflake_client)
        self.role_validator = RBACValidator(self.role_repository)
        self.audit_logger = APIAuditLogger()
        self.rbac_execution_gateway = SnowflakeRBACExecutor(self.snowflake_client, self.role_repository)

        self.rbac_service = RBACService(
            role_repository=self.role_repository,
            binding_repository=self.binding_repository,
            validator=self.role_validator,
            audit_logger=self.audit_logger,
            executor=self.rbac_execution_gateway,
        )

        self.offboarding_service = OffboardingService(self.binding_repository)
        self.template_service = TemplateService(
            role_repository=self.role_repository,
            executor=self.rbac_execution_gateway,
            audit_logger=self.audit_logger,
        )
        self.reconciliation_service = ReconciliationService(
            role_repository=self.role_repository,
            executor=self.rbac_execution_gateway,
        )
        self.remediation_service = RemediationService(
            role_repository=self.role_repository,
            binding_repository=self.binding_repository,
            executor=self.rbac_execution_gateway,
            audit_logger=self.audit_logger,
        )
        self.role_grants_service = RoleGrantsService(
            role_repository=self.role_repository,
            validator=self.role_validator,
            audit_logger=self.audit_logger,
            executor=self.rbac_execution_gateway,
        )
        self.database_role_governance_service = DatabaseRoleGovernanceService(
            governance_repository=self.governance_repository,
        )
        self.auto_revoke_service = AutoRevokeService(
            binding_repository=self.binding_repository,
            executor=self.rbac_execution_gateway,
            audit_logger=self.audit_logger,
        )
        self.guardrail_service = GuardrailService(
            role_repository=self.role_repository,
            audit_logger=self.audit_logger,
        )
        self.hierarchy_visualization_service = HierarchyVisualizationService(
            role_repository=self.role_repository,
        )


# Global container instance
_container: Optional[ServiceContainer] = None


def get_container() -> ServiceContainer:
    """Get the global service container"""
    global _container
    if _container is None:
        _container = ServiceContainer()
    return _container


# ============================================================================
# DEPENDENCY OVERRIDES FOR FASTAPI
# ============================================================================

async def get_setup_service() -> SetupService:
    """FastAPI dependency for SetupService"""
    return get_container().setup_service


async def get_rbac_service() -> RBACService:
    """FastAPI dependency for RBACService"""
    return get_container().rbac_service


async def get_offboarding_service() -> OffboardingService:
    """FastAPI dependency for OffboardingService"""
    return get_container().offboarding_service


async def get_template_service() -> TemplateService:
    """FastAPI dependency for TemplateService"""
    return get_container().template_service


async def get_reconciliation_service() -> ReconciliationService:
    """FastAPI dependency for ReconciliationService"""
    return get_container().reconciliation_service


async def get_remediation_service() -> RemediationService:
    """FastAPI dependency for RemediationService"""
    return get_container().remediation_service


async def get_role_grants_service() -> RoleGrantsService:
    """FastAPI dependency for RoleGrantsService"""
    return get_container().role_grants_service


async def get_database_role_governance_service() -> DatabaseRoleGovernanceService:
    """FastAPI dependency for DatabaseRoleGovernanceService"""
    return get_container().database_role_governance_service


async def get_auto_revoke_service() -> AutoRevokeService:
    """FastAPI dependency for AutoRevokeService"""
    return get_container().auto_revoke_service


async def get_guardrail_service() -> GuardrailService:
    """FastAPI dependency for GuardrailService"""
    return get_container().guardrail_service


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
    if container.snowflake_client:
        container.snowflake_client.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""

    app = FastAPI(
        title="InterLock",
        description="FastAPI backend for RBAC and governance management",
        version="1.0.0",
        lifespan=lifespan,
    )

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

    # ========================================================================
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

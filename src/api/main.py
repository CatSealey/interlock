"""FastAPI application factory and configuration"""

from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.api.v1 import setup, rbac, rls, sod, user, integrations, auth_network, monitoring, health_checks, data_governance, migration, templates, settings
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient
from src.infrastructure.snowflake_gateway.setup_service import SetupService
# Repositories
from src.infrastructure.rbac_repository import RoleRepositoryImpl, RoleBindingRepositoryImpl
from src.infrastructure.governance_repository import GovernanceRepositoryImpl
from src.infrastructure.rls_repository import RLSPolicyRepositoryImpl, RLSAssignmentRepositoryImpl
from src.infrastructure.sod_repository import SoDConstraintRepositoryImpl, SoDViolationRepositoryImpl
from src.infrastructure.user_repository import UserRepositoryImpl, AuthPolicyRepositoryImpl
from src.infrastructure.integrations_repository import IntegrationRepositoryImpl, IntegrationLogRepositoryImpl
from src.infrastructure.auth_network_repository import PolicyRepositoryImpl as NetworkPolicyRepositoryImpl
from src.infrastructure.monitoring_repository import MetricRepositoryImpl, AlertRepositoryImpl
from src.infrastructure.health_checks_repository import HealthScanRepositoryImpl, ViolationRepositoryImpl
from src.infrastructure.data_governance_repository import AssetRepositoryImpl, LineageRepositoryImpl, ClassificationRepositoryImpl, QualityMetricRepositoryImpl
from src.infrastructure.migration_repository import PlanRepositoryImpl as MigrationPlanRepositoryImpl
from src.infrastructure.templates_repository import TemplateRepositoryImpl, ComplianceDocumentRepositoryImpl, AuditRepositoryImpl as TemplateAuditRepositoryImpl
from src.infrastructure.settings_repository import SettingsRepository

# Services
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
from src.domain.rls.services import RLSService
from src.domain.rls.validators import RLSValidator
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator
from src.domain.user.services import UserService
from src.domain.user.validators import UserValidator
from src.domain.integrations.services import IntegrationService
from src.domain.integrations.validators import IntegrationValidator
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.monitoring.services import MonitoringService
from src.domain.monitoring.validators import MetricValidator
from src.domain.health_checks.services import HealthCheckService
from src.domain.health_checks.validators import HealthCheckValidatorImpl
from src.domain.data_governance.services import DataGovernanceService
from src.domain.data_governance.validators import DataGovernanceValidator
from src.domain.migration.services import MigrationService
from src.domain.migration.validators import MigrationValidator
from src.domain.templates.services import TemplateService as DataGovernanceTemplateService
from src.domain.templates.validators import TemplateValidator
from src.domain.settings.services import SettingsService

from src.infrastructure.persistence.api_audit_logger import APIAuditLogger
from src.infrastructure.snowflake_gateway.rbac_execution_gateway import SnowflakeRBACExecutor


# ============================================================================
# DEPENDENCY INJECTION & CONTAINER SETUP
# ============================================================================

class ServiceContainer:
    """Dependency injection container for API services"""

    def __init__(self):
        self.snowflake_client = SnowflakeClient()
        self.audit_logger = APIAuditLogger()
        self.setup_service = SetupService(self.snowflake_client)

        # Repositories
        self.role_repository = RoleRepositoryImpl(self.snowflake_client)
        self.binding_repository = RoleBindingRepositoryImpl(self.snowflake_client)
        self.governance_repository = GovernanceRepositoryImpl(self.snowflake_client)
        self.rls_policy_repository = RLSPolicyRepositoryImpl(self.snowflake_client)
        self.rls_assignment_repository = RLSAssignmentRepositoryImpl(self.snowflake_client)
        self.sod_constraint_repository = SoDConstraintRepositoryImpl(self.snowflake_client)
        self.sod_violation_repository = SoDViolationRepositoryImpl(self.snowflake_client)
        self.user_repository = UserRepositoryImpl(self.snowflake_client)
        self.auth_policy_repository = AuthPolicyRepositoryImpl(self.snowflake_client)
        self.integration_repository = IntegrationRepositoryImpl(self.snowflake_client)
        self.integration_log_repository = IntegrationLogRepositoryImpl(self.snowflake_client)
        self.network_policy_repository = NetworkPolicyRepositoryImpl(self.snowflake_client)
        self.metric_repository = MetricRepositoryImpl(self.snowflake_client)
        self.alert_repository = AlertRepositoryImpl(self.snowflake_client)
        self.health_scan_repository = HealthScanRepositoryImpl(self.snowflake_client)
        self.violation_repository = ViolationRepositoryImpl(self.snowflake_client)
        self.asset_repository = AssetRepositoryImpl(self.snowflake_client)
        self.lineage_repository = LineageRepositoryImpl(self.snowflake_client)
        self.classification_repository = ClassificationRepositoryImpl(self.snowflake_client)
        self.quality_metric_repository = QualityMetricRepositoryImpl(self.snowflake_client)
        self.migration_plan_repository = MigrationPlanRepositoryImpl(self.snowflake_client)
        self.template_repository = TemplateRepositoryImpl(self.snowflake_client)
        self.compliance_document_repository = ComplianceDocumentRepositoryImpl(self.snowflake_client)
        self.template_audit_repository = TemplateAuditRepositoryImpl(self.snowflake_client)
        self.settings_repository = SettingsRepository(self.snowflake_client)

        # Validators
        self.role_validator = RBACValidator(self.role_repository)
        self.rls_validator = RLSValidator()
        self.sod_validator = SoDValidator()
        self.user_validator = UserValidator()
        self.integration_validator = IntegrationValidator()
        self.auth_network_validator = AuthNetworkValidator()
        self.metric_validator = MetricValidator()
        self.health_check_validator = HealthCheckValidatorImpl()
        self.data_governance_validator = DataGovernanceValidator()
        self.migration_validator = MigrationValidator()
        self.template_validator = TemplateValidator()

        # Gateway
        self.rbac_execution_gateway = SnowflakeRBACExecutor(self.snowflake_client, self.role_repository)

        # Services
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
        
        self.rls_service = RLSService(
            policy_repository=self.rls_policy_repository,
            assignment_repository=self.rls_assignment_repository,
            validator=self.rls_validator,
            audit_logger=self.audit_logger,
        )
        
        self.sod_service = SoDService(
            constraint_repository=self.sod_constraint_repository,
            violation_repository=self.sod_violation_repository,
            validator=self.sod_validator,
            audit_logger=self.audit_logger,
        )
        
        self.user_service = UserService(
            user_repository=self.user_repository,
            auth_policy_repository=self.auth_policy_repository,
            validator=self.user_validator,
            audit_logger=self.audit_logger,
        )
        
        self.integration_service = IntegrationService(
            integration_repository=self.integration_repository,
            log_repository=self.integration_log_repository,
            validator=self.integration_validator,
            audit_logger=self.audit_logger,
        )
        
        self.auth_network_service = AuthNetworkSecurityService(
            policy_repository=self.network_policy_repository,
            validator=self.auth_network_validator,
            audit_logger=self.audit_logger,
        )
        
        self.monitoring_service = MonitoringService(
            metric_repository=self.metric_repository,
            alert_repository=self.alert_repository,
            anomaly_repository=self.alert_repository, # Assuming same repo for now as in container.py
            audit_logger=self.audit_logger,
        )
        
        self.health_check_service = HealthCheckService(
            scan_repository=self.health_scan_repository,
            violation_repository=self.violation_repository,
            validator=self.health_check_validator,
            audit_logger=self.audit_logger,
        )
        
        self.data_governance_service = DataGovernanceService(
            asset_repo=self.asset_repository,
            lineage_repo=self.lineage_repository,
            classification_repo=self.classification_repository,
            quality_repo=self.quality_metric_repository,
            validator=self.data_governance_validator,
            audit_logger=self.audit_logger,
        )
        
        self.migration_service = MigrationService(
            plan_repository=self.migration_plan_repository,
            validator=self.migration_validator,
            audit_logger=self.audit_logger,
        )
        
        self.data_governance_template_service = DataGovernanceTemplateService(
            template_repo=self.template_repository,
            document_repo=self.compliance_document_repository,
            audit_repo=self.template_audit_repository,
            validator=self.template_validator,
            audit_logger=self.audit_logger,
        )

        self.settings_service = SettingsService(
            repository=self.settings_repository,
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


async def get_rls_service() -> RLSService:
    """FastAPI dependency for RLSService"""
    return get_container().rls_service


async def get_sod_service() -> SoDService:
    """FastAPI dependency for SoDService"""
    return get_container().sod_service


async def get_user_service() -> UserService:
    """FastAPI dependency for UserService"""
    return get_container().user_service


async def get_integration_service() -> IntegrationService:
    """FastAPI dependency for IntegrationService"""
    return get_container().integration_service


async def get_auth_network_service() -> AuthNetworkSecurityService:
    """FastAPI dependency for AuthNetworkSecurityService"""
    return get_container().auth_network_service


async def get_monitoring_service() -> MonitoringService:
    """FastAPI dependency for MonitoringService"""
    return get_container().monitoring_service


async def get_health_check_service() -> HealthCheckService:
    """FastAPI dependency for HealthCheckService"""
    return get_container().health_check_service


async def get_data_governance_service() -> DataGovernanceService:
    """FastAPI dependency for DataGovernanceService"""
    return get_container().data_governance_service


async def get_migration_service() -> MigrationService:
    """FastAPI dependency for MigrationService"""
    return get_container().migration_service


async def get_data_governance_template_service() -> DataGovernanceTemplateService:
    """FastAPI dependency for DataGovernanceTemplateService"""
    return get_container().data_governance_template_service


async def get_settings_service() -> SettingsService:
    """FastAPI dependency for SettingsService"""
    return get_container().settings_service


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
    app.include_router(rls.router)
    app.include_router(sod.router)
    app.include_router(user.router)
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

"""Dependency Injection Container - Wires all dependencies"""

from typing import Dict, Callable, Any, Optional
import logging
import streamlit as st
from src.domain.rbac.contracts import RBACExecutionGateway, GovernanceRepository
from src.domain.rbac.services import RBACService
from src.domain.rbac.validators import RBACValidator
from src.domain.rbac.offboarding import OffboardingService
from src.domain.rbac.reconciliation import ReconciliationService
from src.domain.rbac.template_service import TemplateService
from src.domain.rbac.hierarchy_visualization import HierarchyVisualizationService
from src.domain.rbac.expiration_service import ExpirationService
from src.domain.rbac.database_role_service import DatabaseRoleServiceImpl
from src.domain.rls.services import RLSService
from src.domain.rls.validators import RLSValidator
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator
from src.domain.user.services import UserService
from src.domain.user.validators import UserValidator
from src.domain.user.provisioning_service import ProvisioningService
from src.domain.user.role_assignment_service import RoleAssignmentService
from src.domain.user.offboarding_lifecycle_service import OffboardingLifecycleService
from src.domain.user.credential_governance_service import CredentialGovernanceService
from src.domain.user.partner_access_service import PartnerAccessService
from src.domain.user.service_account_service import ServiceAccountService
from src.domain.integrations.services import IntegrationService
from src.domain.integrations.validators import IntegrationValidator
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.templates.services import TemplateService as TemplateServiceDataGovernance
from src.domain.templates.validators import TemplateValidator
from src.domain.monitoring.services import MonitoringService
from src.domain.monitoring.validators import MetricValidator
from src.domain.health_checks.services import HealthCheckService
from src.domain.health_checks.validators import HealthCheckValidatorImpl
from src.domain.data_governance.services import DataGovernanceService
from src.domain.data_governance.validators import DataGovernanceValidator
from src.domain.migration.services import MigrationService
from src.domain.migration.validators import MigrationValidator
from src.domain.audit.services import AuditService
from src.domain.notifications.services import NotificationService
from src.domain.settings.services import SettingsService
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.setup_service import SetupServiceProtocol
from src.infrastructure.database_factory import DatabaseClientFactory
from src.infrastructure.provider_config import resolve_provider
from src.infrastructure.rbac_repository import RoleRepositoryImpl, RoleBindingRepositoryImpl
from src.infrastructure.governance_repository import GovernanceRepositoryImpl
from src.infrastructure.settings_repository import SettingsRepository
from src.infrastructure.rls_repository import RLSPolicyRepositoryImpl, RLSAssignmentRepositoryImpl
from src.infrastructure.sod_repository import SoDConstraintRepositoryImpl, SoDViolationRepositoryImpl
from src.infrastructure.user_repository import (
    UserRepositoryImpl,
    AuthPolicyRepositoryImpl,
    PartnerAccessRepositoryImpl,
    UserCredentialRepositoryImpl,
    SCIMRepositoryImpl,
)
from src.infrastructure.user_governance_repository import (
    KeyRotationRepositoryImpl,
    OffboardingCaseRepositoryImpl,
    ProvisioningRequestRepositoryImpl,
    ServiceAccountRegistryRepositoryImpl,
    SoDExceptionRequestRepositoryImpl,
)
from src.infrastructure.user_governance_gateway_factory import UserGovernanceGatewayFactory
from src.infrastructure.integrations_repository import IntegrationRepositoryImpl, IntegrationLogRepositoryImpl
from src.infrastructure.auth_network_repository import PolicyRepositoryImpl, IPWhitelistRepositoryImpl
from src.infrastructure.templates_repository import (
    TemplateRepositoryImpl,
    ComplianceDocumentRepositoryImpl,
    AuditRepositoryImpl,
)
from src.infrastructure.monitoring_repository import MetricRepositoryImpl, AlertRepositoryImpl
from src.infrastructure.health_checks_repository import HealthScanRepositoryImpl, ViolationRepositoryImpl
from src.infrastructure.data_governance_repository import (
    AssetRepositoryImpl,
    LineageRepositoryImpl,
    ClassificationRepositoryImpl,
    QualityMetricRepositoryImpl,
)
from src.infrastructure.migration_repository import PlanRepositoryImpl, AssessmentRepositoryImpl
from src.infrastructure.persistence.audit_logger import StreamlitAuditLogger
from src.infrastructure.rbac_executor_factory import RBACExecutionGatewayFactory
from src.infrastructure.setup_service_factory import SetupServiceFactory
from src.application.rbac_use_cases import CreateRoleUseCase, GrantRoleUseCase, RevokeRoleUseCase, OffboardUserUseCase, DeployTemplateUseCase
from src.application.rls_use_cases import CreatePolicyUseCase, AssignPolicyUseCase, RevokeAssignmentUseCase
from src.application.sod_use_cases import CreateConstraintUseCase, ReportViolationUseCase, ResolveViolationUseCase
from src.application.user_use_cases import CreateUserUseCase, AssignAuthPolicyUseCase, DisableUserUseCase
from src.application.integrations_use_cases import CreateIntegrationUseCase, LogIntegrationActivityUseCase, DeleteIntegrationUseCase
from src.application.auth_network_use_cases import (
    CreateNetworkPolicyUseCase,
    CreateAuthenticationPolicyUseCase,
    ValidateComplianceUseCase,
    GetComplianceRulesUseCase,
)

logger = logging.getLogger(__name__)


class ApplicationContainer:
    """
    Dependency Injection Container.

    Manages object creation and wiring of dependencies.
    Single source of truth for all dependencies.
    """

    def __init__(self) -> None:
        self._factories: Dict[str, tuple[Callable[[], Any], bool]] = {}
        self._singletons: Dict[str, Any] = {}
        self._register_defaults()

    def _register_defaults(self) -> None:
        """Register default implementations"""

        # =====================================================================
        # INFRASTRUCTURE LAYER SINGLETONS
        # =====================================================================

        def create_database_client() -> DatabaseClientProtocol:
            """Get cached database client for the selected provider."""
            return DatabaseClientFactory.create()

        def create_audit_logger() -> StreamlitAuditLogger:
            return StreamlitAuditLogger()

        def create_setup_service() -> SetupServiceProtocol:
            return SetupServiceFactory.create(client=self.get('database_client'))

        self.register('database_client', create_database_client, singleton=True)
        self.register('audit_logger', create_audit_logger, singleton=True)
        self.register('setup_service', create_setup_service, singleton=True)

        # =====================================================================
        # PERSISTENCE LAYER SINGLETONS
        # =====================================================================

        def create_role_repo() -> RoleRepositoryImpl:
            return RoleRepositoryImpl(self.get('database_client'))

        def create_binding_repo() -> RoleBindingRepositoryImpl:
            return RoleBindingRepositoryImpl(self.get('database_client'))

        def create_rls_policy_repo() -> RLSPolicyRepositoryImpl:
            return RLSPolicyRepositoryImpl(self.get('database_client'))

        def create_rls_assignment_repo() -> RLSAssignmentRepositoryImpl:
            return RLSAssignmentRepositoryImpl(self.get('database_client'))

        def create_sod_constraint_repo() -> SoDConstraintRepositoryImpl:
            return SoDConstraintRepositoryImpl(self.get('database_client'))

        def create_sod_violation_repo() -> SoDViolationRepositoryImpl:
            return SoDViolationRepositoryImpl(self.get('database_client'))

        def create_user_repo() -> UserRepositoryImpl:
            return UserRepositoryImpl(self.get('database_client'))

        def create_auth_policy_repo() -> AuthPolicyRepositoryImpl:
            return AuthPolicyRepositoryImpl(self.get('database_client'))

        def create_partner_repo() -> PartnerAccessRepositoryImpl:
            return PartnerAccessRepositoryImpl(self.get('database_client'))

        def create_credential_repo() -> UserCredentialRepositoryImpl:
            return UserCredentialRepositoryImpl(self.get('database_client'))

        def create_scim_repo() -> SCIMRepositoryImpl:
            return SCIMRepositoryImpl(self.get('database_client'))

        def create_integration_repo() -> IntegrationRepositoryImpl:
            return IntegrationRepositoryImpl(self.get('database_client'))

        def create_integration_log_repo() -> IntegrationLogRepositoryImpl:
            return IntegrationLogRepositoryImpl(self.get('database_client'))

        def create_auth_network_policy_repo() -> PolicyRepositoryImpl:
            return PolicyRepositoryImpl(self.get('database_client'))

        def create_ip_whitelist_repo() -> IPWhitelistRepositoryImpl:
            return IPWhitelistRepositoryImpl(self.get('database_client'))

        def create_template_repo() -> TemplateRepositoryImpl:
            return TemplateRepositoryImpl(self.get('database_client'))

        def create_document_repo() -> ComplianceDocumentRepositoryImpl:
            return ComplianceDocumentRepositoryImpl(self.get('database_client'))

        def create_audit_repo() -> AuditRepositoryImpl:
            return AuditRepositoryImpl(self.get('database_client'))

        def create_metric_repo() -> MetricRepositoryImpl:
            return MetricRepositoryImpl(self.get('database_client'))

        def create_alert_repo() -> AlertRepositoryImpl:
            return AlertRepositoryImpl(self.get('database_client'))

        def create_health_scan_repo() -> HealthScanRepositoryImpl:
            return HealthScanRepositoryImpl(self.get('database_client'))

        def create_violation_repo() -> ViolationRepositoryImpl:
            return ViolationRepositoryImpl(self.get('database_client'))

        def create_asset_repo() -> AssetRepositoryImpl:
            return AssetRepositoryImpl(self.get('database_client'))

        def create_lineage_repo() -> LineageRepositoryImpl:
            return LineageRepositoryImpl(self.get('database_client'))

        def create_classification_repo() -> ClassificationRepositoryImpl:
            return ClassificationRepositoryImpl(self.get('database_client'))

        def create_quality_metric_repo() -> QualityMetricRepositoryImpl:
            return QualityMetricRepositoryImpl(self.get('database_client'))

        def create_migration_plan_repo() -> PlanRepositoryImpl:
            return PlanRepositoryImpl(self.get('database_client'))

        def create_assessment_repo() -> AssessmentRepositoryImpl:
            return AssessmentRepositoryImpl(self.get('database_client'))

        def create_governance_repo() -> GovernanceRepositoryImpl:
            # The gateway supplies provider-specific catalog inspection
            return GovernanceRepositoryImpl(
                self.get('database_client'), gateway=self.get('rbac_executor')
            )

        def create_settings_repo() -> SettingsRepository:
            return SettingsRepository(self.get('database_client'))

        def create_provisioning_request_repo() -> ProvisioningRequestRepositoryImpl:
            return ProvisioningRequestRepositoryImpl(self.get('database_client'))

        def create_sod_exception_repo() -> SoDExceptionRequestRepositoryImpl:
            return SoDExceptionRequestRepositoryImpl(self.get('database_client'))

        def create_offboarding_case_repo() -> OffboardingCaseRepositoryImpl:
            return OffboardingCaseRepositoryImpl(self.get('database_client'))

        def create_key_rotation_repo() -> KeyRotationRepositoryImpl:
            return KeyRotationRepositoryImpl(self.get('database_client'))

        def create_service_account_registry_repo() -> ServiceAccountRegistryRepositoryImpl:
            return ServiceAccountRegistryRepositoryImpl(self.get('database_client'))

        self.register('role_repository', create_role_repo, singleton=True)
        self.register('binding_repository', create_binding_repo, singleton=True)
        self.register('rls_policy_repository', create_rls_policy_repo, singleton=True)
        self.register('rls_assignment_repository', create_rls_assignment_repo, singleton=True)
        self.register('sod_constraint_repository', create_sod_constraint_repo, singleton=True)
        self.register('sod_violation_repository', create_sod_violation_repo, singleton=True)
        self.register('user_repository', create_user_repo, singleton=True)
        self.register('auth_policy_repository', create_auth_policy_repo, singleton=True)
        self.register('partner_repository', create_partner_repo, singleton=True)
        self.register('credential_repository', create_credential_repo, singleton=True)
        self.register('scim_repository', create_scim_repo, singleton=True)
        self.register('integration_repository', create_integration_repo, singleton=True)
        self.register('integration_log_repository', create_integration_log_repo, singleton=True)
        self.register('auth_network_policy_repository', create_auth_network_policy_repo, singleton=True)
        self.register('ip_whitelist_repository', create_ip_whitelist_repo, singleton=True)
        self.register('template_repository', create_template_repo, singleton=True)
        self.register('document_repository', create_document_repo, singleton=True)
        self.register('audit_repository', create_audit_repo, singleton=True)
        self.register('metric_repository', create_metric_repo, singleton=True)
        self.register('alert_repository', create_alert_repo, singleton=True)
        self.register('health_scan_repository', create_health_scan_repo, singleton=True)
        self.register('violation_repository', create_violation_repo, singleton=True)
        self.register('asset_repository', create_asset_repo, singleton=True)
        self.register('lineage_repository', create_lineage_repo, singleton=True)
        self.register('classification_repository', create_classification_repo, singleton=True)
        self.register('quality_metric_repository', create_quality_metric_repo, singleton=True)
        self.register('migration_plan_repository', create_migration_plan_repo, singleton=True)
        self.register('assessment_repository', create_assessment_repo, singleton=True)
        self.register('governance_repository', create_governance_repo, singleton=True)
        self.register('settings_repository', create_settings_repo, singleton=True)
        self.register('provisioning_request_repository', create_provisioning_request_repo, singleton=True)
        self.register('sod_exception_repository', create_sod_exception_repo, singleton=True)
        self.register('offboarding_case_repository', create_offboarding_case_repo, singleton=True)
        self.register('key_rotation_repository', create_key_rotation_repo, singleton=True)
        self.register('service_account_registry_repository', create_service_account_registry_repo, singleton=True)

        # =====================================================================
        # VALIDATORS SINGLETONS
        # =====================================================================

        def create_rbac_validator() -> RBACValidator:
            return RBACValidator(role_repository=self.get('role_repository'))

        def create_auth_network_validator() -> AuthNetworkValidator:
            return AuthNetworkValidator()

        def create_rls_validator() -> RLSValidator:
            return RLSValidator()

        def create_sod_validator() -> SoDValidator:
            return SoDValidator()

        def create_user_validator() -> UserValidator:
            return UserValidator()

        def create_integration_validator() -> IntegrationValidator:
            return IntegrationValidator()

        def create_template_validator() -> TemplateValidator:
            return TemplateValidator()

        def create_monitoring_validator() -> MetricValidator:
            return MetricValidator()

        def create_health_check_validator() -> HealthCheckValidatorImpl:
            return HealthCheckValidatorImpl()

        def create_data_governance_validator() -> DataGovernanceValidator:
            return DataGovernanceValidator()

        def create_migration_validator() -> MigrationValidator:
            return MigrationValidator()

        self.register('rbac_validator', create_rbac_validator, singleton=True)
        self.register('rls_validator', create_rls_validator, singleton=True)
        self.register('sod_validator', create_sod_validator, singleton=True)
        self.register('user_validator', create_user_validator, singleton=True)
        self.register('integration_validator', create_integration_validator, singleton=True)
        self.register('auth_network_validator', create_auth_network_validator, singleton=True)
        self.register('template_validator', create_template_validator, singleton=True)
        self.register('monitoring_validator', create_monitoring_validator, singleton=True)
        self.register('health_check_validator', create_health_check_validator, singleton=True)
        self.register('data_governance_validator', create_data_governance_validator, singleton=True)
        self.register('migration_validator', create_migration_validator, singleton=True)

        # =====================================================================
        # DOMAIN SERVICES SINGLETONS
        # =====================================================================

        def create_rbac_executor() -> RBACExecutionGateway:
            # Define MockRBACExecutor as fallback only if real connection fails
            class MockRBACExecutor:
                """Fallback executor when Snowflake connection is unavailable"""
                provider: str = "mock"
                session: Optional[Any] = None

                def __init__(self):
                    self.session = None

                def create_account_role(self, role_name: str, comment: str = "") -> bool:
                    return True
                def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
                    return True
                def grant_role_to_user(self, role_name: str, user_name: str) -> bool:
                    return True
                def revoke_role_from_user(self, role_name: str, user_name: str) -> bool:
                    return True
                def revoke_role_from_role(self, parent_role: str, child_role: str) -> bool:
                    return True
                def delete_role(self, role_name: str) -> bool:
                    return True
                def get_provider_roles(self) -> list:
                    return []
                def get_actual_role_hierarchy(self) -> Dict[str, list]:
                    return {}
                def list_databases(self) -> list:
                    return []

            # Try to create a real provider executor, fall back to mock only if connection fails
            try:
                return RBACExecutionGatewayFactory.create(
                    session=self.get('database_client'),
                    role_repo=self.get('role_repository'),
                )
            except Exception as e:
                # No real database connection available - use fallback executor
                print(f"⚠️  No {resolve_provider()} connection available: {str(e)}")
                print("    Using fallback executor - operations will not persist to the database")
                return MockRBACExecutor()

        def create_rbac_service() -> RBACService:
            return RBACService(
                role_repository=self.get('role_repository'),
                binding_repository=self.get('binding_repository'),
                validator=self.get('rbac_validator'),
                audit_logger=self.get('audit_logger'),
                executor=self.get('rbac_executor'),
            )

        def create_offboarding_service() -> OffboardingService:
            return OffboardingService(
                binding_repository=self.get('binding_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_reconciliation_service() -> ReconciliationService:
            return ReconciliationService(
                role_repository=self.get('role_repository'),
                executor=self.get('rbac_executor'),
            )

        def create_template_service() -> TemplateService:
            return TemplateService(
                role_repository=self.get('role_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_hierarchy_visualization_service() -> HierarchyVisualizationService:
            return HierarchyVisualizationService(
                role_repository=self.get('role_repository'),
                executor=self.get('rbac_executor'),
            )

        def create_expiration_service() -> ExpirationService:
            return ExpirationService(
                binding_repository=self.get('binding_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_auth_network_service() -> AuthNetworkSecurityService:
            return AuthNetworkSecurityService(
                policy_repository=self.get('auth_network_policy_repository'),
                validator=self.get('auth_network_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_settings_service() -> SettingsService:
            return SettingsService(
                repository=self.get('settings_repository'),
            )

        def create_rls_service() -> RLSService:
            return RLSService(
                policy_repository=self.get('rls_policy_repository'),
                assignment_repository=self.get('rls_assignment_repository'),
                validator=self.get('rls_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_sod_service() -> SoDService:
            return SoDService(
                constraint_repository=self.get('sod_constraint_repository'),
                violation_repository=self.get('sod_violation_repository'),
                validator=self.get('sod_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_user_service() -> UserService:
            return UserService(
                user_repository=self.get('user_repository'),
                auth_policy_repository=self.get('auth_policy_repository'),
                partner_repository=self.get('partner_repository'),
                credential_repository=self.get('credential_repository'),
                scim_repository=self.get('scim_repository'),
                validator=self.get('user_validator'),
                audit_logger=self.get('audit_logger'),
                settings_service=self.get('settings_service'),
            )

        def create_provisioning_service() -> ProvisioningService:
            return ProvisioningService(
                gateway=UserGovernanceGatewayFactory.provisioning(self.get('database_client')),
                request_repository=self.get('provisioning_request_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_role_assignment_service() -> RoleAssignmentService:
            return RoleAssignmentService(
                binding_repository=self.get('binding_repository'),
                constraint_repository=self.get('sod_constraint_repository'),
                exception_repository=self.get('sod_exception_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_offboarding_lifecycle_service() -> OffboardingLifecycleService:
            return OffboardingLifecycleService(
                gateway=UserGovernanceGatewayFactory.lifecycle(self.get('database_client')),
                case_repository=self.get('offboarding_case_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_credential_governance_service() -> CredentialGovernanceService:
            return CredentialGovernanceService(
                gateway=UserGovernanceGatewayFactory.credentials(self.get('database_client')),
                rotation_repository=self.get('key_rotation_repository'),
                credential_repository=self.get('credential_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_partner_access_service() -> PartnerAccessService:
            return PartnerAccessService(
                partner_repository=self.get('partner_repository'),
                user_repository=self.get('user_repository'),
                gateway=UserGovernanceGatewayFactory.network(self.get('database_client')),
                audit_logger=self.get('audit_logger'),
            )

        def create_service_account_service() -> ServiceAccountService:
            return ServiceAccountService(
                gateway=UserGovernanceGatewayFactory.service_accounts(self.get('database_client')),
                registry_repository=self.get('service_account_registry_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_integration_service() -> IntegrationService:
            return IntegrationService(
                integration_repository=self.get('integration_repository'),
                log_repository=self.get('integration_log_repository'),
                validator=self.get('integration_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_template_service_data_governance() -> TemplateServiceDataGovernance:
            return TemplateServiceDataGovernance(
                template_repo=self.get('template_repository'),
                document_repo=self.get('document_repository'),
                audit_repo=self.get('audit_repository'),
                validator=self.get('template_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_monitoring_service() -> MonitoringService:
            return MonitoringService(
                metric_repository=self.get('metric_repository'),
                alert_repository=self.get('alert_repository'),
                anomaly_repository=self.get('alert_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_health_check_service() -> HealthCheckService:
            return HealthCheckService(
                scan_repository=self.get('health_scan_repository'),
                violation_repository=self.get('violation_repository'),
                validator=self.get('health_check_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_data_governance_service() -> DataGovernanceService:
            return DataGovernanceService(
                asset_repo=self.get('asset_repository'),
                lineage_repo=self.get('lineage_repository'),
                classification_repo=self.get('classification_repository'),
                quality_repo=self.get('quality_metric_repository'),
                validator=self.get('data_governance_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_migration_service() -> MigrationService:
            return MigrationService(
                plan_repository=self.get('migration_plan_repository'),
                validator=self.get('migration_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_audit_service() -> AuditService:
            return AuditService(audit_logger=self.get('audit_logger'))

        def create_notification_service() -> NotificationService:
            return NotificationService(audit_logger=self.get('audit_logger'))

        def create_database_role_service() -> DatabaseRoleServiceImpl:
            return DatabaseRoleServiceImpl(
                repository=self.get('governance_repository'),
                gateway=self.get('rbac_executor'),
            )

        self.register('rbac_executor', create_rbac_executor, singleton=True)
        self.register('rbac_service', create_rbac_service, singleton=True)
        self.register('settings_service', create_settings_service, singleton=True)
        self.register('database_role_service', create_database_role_service, singleton=True)
        self.register('offboarding_service', create_offboarding_service, singleton=True)
        self.register('reconciliation_service', create_reconciliation_service, singleton=True)
        self.register('template_service', create_template_service, singleton=True)
        self.register('hierarchy_visualization_service', create_hierarchy_visualization_service, singleton=True)
        self.register('expiration_service', create_expiration_service, singleton=True)
        self.register('rls_service', create_rls_service, singleton=True)
        self.register('sod_service', create_sod_service, singleton=True)
        self.register('user_service', create_user_service, singleton=True)
        self.register('provisioning_service', create_provisioning_service, singleton=True)
        self.register('role_assignment_service', create_role_assignment_service, singleton=True)
        self.register('offboarding_lifecycle_service', create_offboarding_lifecycle_service, singleton=True)
        self.register('credential_governance_service', create_credential_governance_service, singleton=True)
        self.register('partner_access_service', create_partner_access_service, singleton=True)
        self.register('service_account_service', create_service_account_service, singleton=True)
        self.register('integration_service', create_integration_service, singleton=True)
        self.register('auth_network_service', create_auth_network_service, singleton=True)
        self.register('template_service_data_governance', create_template_service_data_governance, singleton=True)
        self.register('monitoring_service', create_monitoring_service, singleton=True)
        self.register('health_check_service', create_health_check_service, singleton=True)
        self.register('data_governance_service', create_data_governance_service, singleton=True)
        self.register('governance_service', create_data_governance_service, singleton=True)
        self.register('migration_service', create_migration_service, singleton=True)
        self.register('setup_service', create_setup_service, singleton=True)
        self.register('audit_service', create_audit_service, singleton=True)
        self.register('notification_service', create_notification_service, singleton=True)

        # =====================================================================
        # USE CASES SINGLETONS
        # =====================================================================

        def create_role_use_case() -> CreateRoleUseCase:
            return CreateRoleUseCase(self.get('rbac_service'))

        def create_network_policy_use_case() -> CreateNetworkPolicyUseCase:
            return CreateNetworkPolicyUseCase(self.get('auth_network_service'))

        def create_auth_policy_use_case() -> CreateAuthenticationPolicyUseCase:
            return CreateAuthenticationPolicyUseCase(self.get('auth_network_service'))

        def validate_compliance_use_case() -> ValidateComplianceUseCase:
            return ValidateComplianceUseCase(self.get('auth_network_service'))

        def get_compliance_rules_use_case() -> GetComplianceRulesUseCase:
            return GetComplianceRulesUseCase(self.get('auth_network_service'))

        def grant_role_use_case() -> GrantRoleUseCase:
            return GrantRoleUseCase(self.get('rbac_service'))

        def revoke_role_use_case() -> RevokeRoleUseCase:
            return RevokeRoleUseCase(self.get('rbac_service'))

        def offboard_user_use_case() -> OffboardUserUseCase:
            return OffboardUserUseCase(self.get('offboarding_service'))

        def deploy_template_use_case() -> DeployTemplateUseCase:
            return DeployTemplateUseCase(self.get('template_service'))

        def create_policy_use_case() -> CreatePolicyUseCase:
            return CreatePolicyUseCase(self.get('rls_service'))

        def assign_policy_use_case() -> AssignPolicyUseCase:
            return AssignPolicyUseCase(self.get('rls_service'))

        def revoke_assignment_use_case() -> RevokeAssignmentUseCase:
            return RevokeAssignmentUseCase(self.get('rls_service'))

        def create_constraint_use_case() -> CreateConstraintUseCase:
            return CreateConstraintUseCase(self.get('sod_service'))

        def report_violation_use_case() -> ReportViolationUseCase:
            return ReportViolationUseCase(self.get('sod_service'))

        def resolve_violation_use_case() -> ResolveViolationUseCase:
            return ResolveViolationUseCase(self.get('sod_service'))

        def create_user_use_case() -> CreateUserUseCase:
            return CreateUserUseCase(self.get('user_service'))

        def assign_auth_policy_use_case() -> AssignAuthPolicyUseCase:
            return AssignAuthPolicyUseCase(self.get('user_service'))

        def disable_user_use_case() -> DisableUserUseCase:
            return DisableUserUseCase(self.get('user_service'))

        def create_integration_use_case() -> CreateIntegrationUseCase:
            return CreateIntegrationUseCase(self.get('integration_service'))

        def log_integration_activity_use_case() -> LogIntegrationActivityUseCase:
            return LogIntegrationActivityUseCase(self.get('integration_service'))

        def delete_integration_use_case() -> DeleteIntegrationUseCase:
            return DeleteIntegrationUseCase(self.get('integration_service'))

        self.register('create_role_use_case', create_role_use_case, singleton=True)
        self.register('grant_role_use_case', grant_role_use_case, singleton=True)
        self.register('revoke_role_use_case', revoke_role_use_case, singleton=True)
        self.register('offboard_user_use_case', offboard_user_use_case, singleton=True)
        self.register('deploy_template_use_case', deploy_template_use_case, singleton=True)
        self.register('create_policy_use_case', create_policy_use_case, singleton=True)
        self.register('assign_policy_use_case', assign_policy_use_case, singleton=True)
        self.register('revoke_assignment_use_case', revoke_assignment_use_case, singleton=True)
        self.register('create_constraint_use_case', create_constraint_use_case, singleton=True)
        self.register('report_violation_use_case', report_violation_use_case, singleton=True)
        self.register('resolve_violation_use_case', resolve_violation_use_case, singleton=True)
        self.register('create_user_use_case', create_user_use_case, singleton=True)
        self.register('assign_auth_policy_use_case', assign_auth_policy_use_case, singleton=True)
        self.register('disable_user_use_case', disable_user_use_case, singleton=True)
        self.register('create_integration_use_case', create_integration_use_case, singleton=True)
        self.register('log_integration_activity_use_case', log_integration_activity_use_case, singleton=True)
        self.register('delete_integration_use_case', delete_integration_use_case, singleton=True)
        self.register('create_network_policy_use_case', create_network_policy_use_case, singleton=True)
        self.register('create_auth_policy_use_case', create_auth_policy_use_case, singleton=True)
        self.register('validate_compliance_use_case', validate_compliance_use_case, singleton=True)
        self.register('get_compliance_rules_use_case', get_compliance_rules_use_case, singleton=True)

    # =========================================================================
    # CONTAINER API
    # =========================================================================

    def get_service(self, service_name: str) -> Any:
        """
        Get service by name (convenience method).

        Args:
            service_name: Service name (e.g., 'auth_network_service')

        Returns:
            Service instance
        """
        return self.get(service_name)

    def register(self, key: str, factory: Callable[[], Any], singleton: bool = False) -> None:
        """
        Register a factory function.

        Args:
            key: Dependency key
            factory: Callable that creates the dependency
            singleton: If True, create once and reuse; if False, create new each time
        """
        self._factories[key] = (factory, singleton)

    def get(self, key: str) -> Any:
        """
        Get instance from container.

        Args:
            key: Dependency key

        Returns:
            Instance of requested dependency
        """
        if key not in self._factories:
            raise ValueError(f"No factory registered for '{key}'")

        factory, singleton = self._factories[key]

        # Return singleton if already created
        if singleton and key in self._singletons:
            return self._singletons[key]

        # Create new instance
        instance = factory()

        # Cache if singleton
        if singleton:
            self._singletons[key] = instance

        return instance

    def clear_singletons(self) -> None:
        """Clear all cached singletons"""
        self._singletons.clear()


def get_application_container(force_refresh: bool = False) -> ApplicationContainer:
    """
    Get or create global application container in session state.

    Args:
        force_refresh: If True, recreate the container (clearing all singletons)

    Returns:
        ApplicationContainer instance
    """
    if 'app_container' not in st.session_state or force_refresh:
        if force_refresh:
            logger.info("Forcing refresh of application container")
        st.session_state['app_container'] = ApplicationContainer()
    return st.session_state['app_container']

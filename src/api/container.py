"""API Service Container - Dependency injection for the API"""

from functools import lru_cache

from src.domain.auth_network.audit_service import AuditService
from src.domain.auth_network.compliance_service import ComplianceService
from src.domain.auth_network.identity_service import IdentityService
from src.domain.auth_network.network_explorer_service import NetworkExplorerService
from src.domain.auth_network.service_principal_service import ServicePrincipalService
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.auth_network.session_security_service import SessionSecurityService
from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.column_level_security.services import CLSService
from src.domain.data_governance.services import DataGovernanceService
from src.domain.data_governance.validators import DataGovernanceValidator
from src.domain.health_checks.services import HealthCheckService
from src.domain.health_checks.validators import HealthCheckValidatorImpl
from src.domain.integrations.services import IntegrationService
from src.domain.integrations.validators import IntegrationValidator
from src.domain.migration.services import MigrationService
from src.domain.migration.studio import MigrationStudioService
from src.domain.migration.validators import MigrationValidator
from src.domain.monitoring.access_history_service import AccessHistoryService
from src.domain.monitoring.alert_monitoring_service import AlertMonitoringService
from src.domain.monitoring.data_ingestion_service import DataIngestionService
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.monitoring_config_service import MonitoringConfigService
from src.domain.monitoring.monitoring_dashboard_service import (
    DashboardReadSources,
    MonitoringDashboardService,
)
from src.domain.monitoring.notification_service import NotificationService
from src.domain.monitoring.rbac_drift_service import RbacDriftService
from src.domain.monitoring.task_monitoring_service import TaskMonitoringService
from src.domain.monitoring.trust_center_service import TrustCenterService
from src.domain.monitoring.webhook_sender import WebhookSender
from src.domain.rbac.auto_revoke_service import AutoRevokeService
from src.domain.rbac.database_role_governance_service import (
    DatabaseRoleGovernanceService,
)
from src.domain.rbac.guardrail_service import GuardrailService
from src.domain.rbac.hierarchy_visualization import HierarchyVisualizationService
from src.domain.rbac.mutation_service import MutationService
from src.domain.rbac.offboarding import OffboardingService
from src.domain.rbac.reconciliation import ReconciliationService
from src.domain.rbac.remediation_service import RemediationService
from src.domain.rbac.role_grants_service import RoleGrantsService

# Services
from src.domain.rbac.services import RBACService
from src.domain.rbac.template_service import TemplateService
from src.domain.rbac.validators import RBACValidator
from src.domain.rls.services import RLSService
from src.domain.rls.validators import RLSValidator
from src.domain.security_governance.services import SecurityGovernanceService
from src.domain.settings.services import SettingsService
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator
from src.domain.templates.services import (
    TemplateService as DataGovernanceTemplateService,
)
from src.domain.templates.validators import TemplateValidator
from src.domain.user.credential_governance_service import CredentialGovernanceService
from src.domain.user.offboarding_lifecycle_service import OffboardingLifecycleService
from src.domain.user.partner_access_service import PartnerAccessService
from src.domain.user.provisioning_service import ProvisioningService
from src.domain.user.role_assignment_service import RoleAssignmentService
from src.domain.user.service_account_service import ServiceAccountService
from src.domain.user.services import UserService
from src.domain.user.validators import UserValidator
from src.infrastructure.auth_network.audit_repository import (
    AuditRepositoryImpl as AuditEventRepositoryImpl,
)
from src.infrastructure.auth_network.auth_network_executor_factory import (
    AuthNetworkExecutionGatewayFactory,
)
from src.infrastructure.auth_network.auth_network_repository import (
    PolicyRepositoryImpl as NetworkPolicyRepositoryImpl,
)
from src.infrastructure.auth_network.identity_repository import IdentityRepositoryImpl
from src.infrastructure.auth_network.network_explorer_repository import (
    NetworkExplorerRepositoryImpl,
)
from src.infrastructure.auth_network.service_principal_repository import (
    ServicePrincipalRepositoryImpl as AuthNetworkServicePrincipalRepositoryImpl,
)
from src.infrastructure.auth_network.session_repository import (
    SessionRepositoryImpl as AuthNetworkSessionRepositoryImpl,
)
from src.infrastructure.column_level_security.cls_repository import (
    CLSPolicyRepositoryImpl,
)
from src.infrastructure.data_governance.data_governance_repository import (
    AssetRepositoryImpl,
    ClassificationRepositoryImpl,
    LineageRepositoryImpl,
    QualityMetricRepositoryImpl,
)
from src.infrastructure.database_factory import DatabaseClientFactory
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.snowflake.snowflake_cls_execution_gateway import (
    SnowflakeCLSExecutionGateway,
)
from src.infrastructure.databases.snowflake.snowflake_rls_execution_gateway import (
    SnowflakeRLSExecutionGateway,
)
from src.infrastructure.health_checks.health_checks_repository import (
    HealthScanRepositoryImpl,
    ViolationRepositoryImpl,
)
from src.infrastructure.integrations.integrations_repository import (
    IntegrationLogRepositoryImpl,
    IntegrationRepositoryImpl,
)
from src.infrastructure.migration.migration_repository import (
    PlanRepositoryImpl as MigrationPlanRepositoryImpl,
)
from src.infrastructure.monitoring.access_history_repository import (
    AccessHistoryRepositoryImpl,
)
from src.infrastructure.monitoring.alert_repository import (
    AlertRepositoryImpl as MonitoringAlertRepositoryImpl,
)
from src.infrastructure.monitoring.ingestion_repository import IngestionRepositoryImpl
from src.infrastructure.monitoring.login_anomaly_repository import (
    LoginAnomalyRepositoryImpl,
)
from src.infrastructure.monitoring.monitoring_config_repository import (
    MonitoringConfigRepositoryImpl,
)
from src.infrastructure.monitoring.monitoring_executor_factory import (
    MonitoringExecutorFactory,
)
from src.infrastructure.monitoring.notification_channel_repository import (
    NotificationChannelRepositoryImpl,
)
from src.infrastructure.monitoring.rbac_drift_repository import RbacDriftRepositoryImpl
from src.infrastructure.monitoring.task_repository import TaskRepositoryImpl
from src.infrastructure.monitoring.trust_center_repository import (
    TrustCenterRepositoryImpl,
)
from src.infrastructure.persistence.api_audit_logger import APIAuditLogger
from src.infrastructure.rbac.governance_repository import GovernanceRepositoryImpl
from src.infrastructure.rbac.rbac_executor_factory import RBACExecutionGatewayFactory

# Repositories
from src.infrastructure.rbac.rbac_repository import (
    MutationRequestRepositoryImpl,
    RoleBindingRepositoryImpl,
    RoleRepositoryImpl,
)
from src.infrastructure.rls.rls_repository import (
    RLSAssignmentRepositoryImpl,
    RLSPolicyRepositoryImpl,
)
from src.infrastructure.security_governance.security_audit_repository import (
    SecurityAuditRepositoryImpl,
)
from src.infrastructure.security_governance.security_governance_repository import (
    PolicyReviewRepositoryImpl,
    TagBindingRepositoryImpl,
)
from src.infrastructure.settings.settings_repository import SettingsRepository
from src.infrastructure.setup_service_factory import SetupServiceFactory
from src.infrastructure.sod.sod_repository import (
    SoDConstraintRepositoryImpl,
    SoDViolationRepositoryImpl,
)
from src.infrastructure.templates.templates_repository import (
    AuditRepositoryImpl as TemplateAuditRepositoryImpl,
)
from src.infrastructure.templates.templates_repository import (
    ComplianceDocumentRepositoryImpl,
    TemplateRepositoryImpl,
)
from src.infrastructure.user.user_governance_gateway_factory import (
    UserGovernanceGatewayFactory,
)
from src.infrastructure.user.user_governance_repository import (
    KeyRotationRepositoryImpl,
    OffboardingCaseRepositoryImpl,
    ProvisioningRequestRepositoryImpl,
    ServiceAccountRegistryRepositoryImpl,
    SoDExceptionRequestRepositoryImpl,
)
from src.infrastructure.user.user_repository import (
    AuthPolicyRepositoryImpl,
    PartnerAccessRepositoryImpl,
    SCIMRepositoryImpl,
    UserCredentialRepositoryImpl,
    UserRepositoryImpl,
)


class ServiceContainer:
    """Dependency injection container for API services"""

    def __init__(self):
        # 1. First, set up basic infrastructure and settings (needed by other services)
        """Initialize the component."""
        self.database_client = DatabaseClientFactory.create()
        # isinstance inline in each conditional (rather than a shared bool,
        # or resolve_provider() == "snowflake") both narrows the type for the
        # gateway constructors below - they take a concrete SnowflakeClient,
        # not the provider-agnostic protocol - and checks the object
        # DatabaseClientFactory actually built, not a second, separately
        # derived guess at which provider that was.
        # Row access policies have no equivalent on every provider yet;
        # RLSService degrades to its governance record alone when this is None.
        self.rls_execution_gateway = (
            SnowflakeRLSExecutionGateway(self.database_client)
            if isinstance(self.database_client, SnowflakeClient) else None
        )
        # Same degrade-gracefully story as rls_execution_gateway, for masking policies.
        self.cls_execution_gateway = (
            SnowflakeCLSExecutionGateway(self.database_client)
            if isinstance(self.database_client, SnowflakeClient) else None
        )
        self.audit_logger = APIAuditLogger()
        self.setup_service = SetupServiceFactory.create(client=self.database_client)
        self.settings_repository = SettingsRepository(self.database_client)
        self.settings_service = SettingsService(repository=self.settings_repository)

        # 2. Then, set up other repositories
        self.role_repository = RoleRepositoryImpl(self.database_client)
        self.binding_repository = RoleBindingRepositoryImpl(self.database_client)
        self.mutation_request_repository = MutationRequestRepositoryImpl(self.database_client)

        # Gateway: needed by the governance repository for catalog inspection
        self.rbac_execution_gateway = RBACExecutionGatewayFactory.create(
            session=self.database_client,
            role_repo=self.role_repository,
        )

        self.governance_repository = GovernanceRepositoryImpl(
            self.database_client, gateway=self.rbac_execution_gateway
        )
        self.rls_policy_repository = RLSPolicyRepositoryImpl(self.database_client)
        self.rls_assignment_repository = RLSAssignmentRepositoryImpl(self.database_client)
        self.tag_binding_repository = TagBindingRepositoryImpl(self.database_client)
        self.policy_review_repository = PolicyReviewRepositoryImpl(self.database_client)
        self.cls_policy_repository = CLSPolicyRepositoryImpl(self.database_client)
        self.security_audit_repository = SecurityAuditRepositoryImpl(self.database_client)
        self.sod_constraint_repository = SoDConstraintRepositoryImpl(self.database_client)
        self.sod_violation_repository = SoDViolationRepositoryImpl(self.database_client)
        self.user_repository = UserRepositoryImpl(self.database_client)
        self.auth_policy_repository = AuthPolicyRepositoryImpl(self.database_client)
        self.partner_repository = PartnerAccessRepositoryImpl(self.database_client)
        self.credential_repository = UserCredentialRepositoryImpl(self.database_client)
        self.scim_repository = SCIMRepositoryImpl(self.database_client)
        self.provisioning_request_repository = ProvisioningRequestRepositoryImpl(
            self.database_client)
        self.sod_exception_repository = SoDExceptionRequestRepositoryImpl(self.database_client)
        self.offboarding_case_repository = OffboardingCaseRepositoryImpl(self.database_client)
        self.key_rotation_repository = KeyRotationRepositoryImpl(self.database_client)
        self.service_account_registry_repository = ServiceAccountRegistryRepositoryImpl(
            self.database_client)
        self.integration_repository = IntegrationRepositoryImpl(self.database_client)
        self.integration_log_repository = IntegrationLogRepositoryImpl(self.database_client)
        self.network_policy_repository = NetworkPolicyRepositoryImpl(self.database_client)
        self.identity_repository = IdentityRepositoryImpl(self.database_client)
        self.audit_event_repository = AuditEventRepositoryImpl(self.database_client)
        self.auth_network_service_principal_repository = AuthNetworkServicePrincipalRepositoryImpl(
            self.database_client)
        self.auth_network_session_repository = AuthNetworkSessionRepositoryImpl(
            self.database_client)
        self.network_explorer_repository = NetworkExplorerRepositoryImpl(self.database_client)
        self.monitoring_drift_repository = RbacDriftRepositoryImpl(self.database_client)
        self.monitoring_task_repository = TaskRepositoryImpl(self.database_client)
        self.monitoring_alert_repository = MonitoringAlertRepositoryImpl(self.database_client)
        self.monitoring_ingestion_repository = IngestionRepositoryImpl(self.database_client)
        self.monitoring_trust_center_repository = TrustCenterRepositoryImpl(self.database_client)
        self.monitoring_access_history_repository = AccessHistoryRepositoryImpl(
            self.database_client)
        self.monitoring_login_anomaly_repository = LoginAnomalyRepositoryImpl(
            self.database_client)
        self.monitoring_notification_repository = NotificationChannelRepositoryImpl(
            self.database_client)
        self.monitoring_config_repository = MonitoringConfigRepositoryImpl(self.database_client)
        self.health_scan_repository = HealthScanRepositoryImpl(self.database_client)
        self.violation_repository = ViolationRepositoryImpl(self.database_client)
        self.asset_repository = AssetRepositoryImpl(self.database_client)
        self.lineage_repository = LineageRepositoryImpl(self.database_client)
        self.classification_repository = ClassificationRepositoryImpl(self.database_client)
        self.quality_metric_repository = QualityMetricRepositoryImpl(self.database_client)
        self.migration_plan_repository = MigrationPlanRepositoryImpl(self.database_client)
        self.template_repository = TemplateRepositoryImpl(self.database_client)
        self.compliance_document_repository = ComplianceDocumentRepositoryImpl(self.database_client)
        self.template_audit_repository = TemplateAuditRepositoryImpl(self.database_client)

        # Validators
        self.role_validator = RBACValidator(self.role_repository)
        self.rls_validator = RLSValidator()
        self.sod_validator = SoDValidator()
        self.user_validator = UserValidator()
        self.integration_validator = IntegrationValidator()
        self.auth_network_validator = AuthNetworkValidator()
        self.health_check_validator = HealthCheckValidatorImpl()
        self.data_governance_validator = DataGovernanceValidator()
        self.migration_validator = MigrationValidator()
        self.template_validator = TemplateValidator()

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
        self.mutation_service = MutationService(self.mutation_request_repository)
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
            executor=self.rbac_execution_gateway,
        )

        self.rls_service = RLSService(
            policy_repository=self.rls_policy_repository,
            assignment_repository=self.rls_assignment_repository,
            validator=self.rls_validator,
            audit_logger=self.audit_logger,
            execution_gateway=self.rls_execution_gateway,
        )
        self.cls_service = CLSService(
            audit_logger=self.audit_logger,
            validator=None,
            policy_repository=self.cls_policy_repository,
            execution_gateway=self.cls_execution_gateway,
        )
        self.security_governance_service = SecurityGovernanceService(
            tag_repository=self.tag_binding_repository,
            review_repository=self.policy_review_repository,
            audit_logger=self.audit_logger,
        )

        self.sod_service = SoDService(
            constraint_repository=self.sod_constraint_repository,
            violation_repository=self.sod_violation_repository,
            validator=self.sod_validator,
            audit_logger=self.audit_logger,
            binding_repository=self.binding_repository,
            role_hierarchy_gateway=self.rbac_execution_gateway,
        )

        self.user_service = UserService(
            user_repository=self.user_repository,
            auth_policy_repository=self.auth_policy_repository,
            partner_repository=self.partner_repository,
            credential_repository=self.credential_repository,
            scim_repository=self.scim_repository,
            validator=self.user_validator,
            audit_logger=self.audit_logger,
            settings_service=self.settings_service,
        )

        # User Management tab workflows - each owns one tab's behaviour and
        # depends only on the gateway role it needs.
        self.provisioning_service = ProvisioningService(
            gateway=UserGovernanceGatewayFactory.provisioning(self.database_client),
            request_repository=self.provisioning_request_repository,
            audit_logger=self.audit_logger,
        )
        self.role_assignment_service = RoleAssignmentService(
            binding_repository=self.binding_repository,
            constraint_repository=self.sod_constraint_repository,
            exception_repository=self.sod_exception_repository,
            executor=self.rbac_execution_gateway,
            audit_logger=self.audit_logger,
        )
        self.offboarding_lifecycle_service = OffboardingLifecycleService(
            gateway=UserGovernanceGatewayFactory.lifecycle(self.database_client),
            case_repository=self.offboarding_case_repository,
            audit_logger=self.audit_logger,
        )
        self.credential_governance_service = CredentialGovernanceService(
            gateway=UserGovernanceGatewayFactory.credentials(self.database_client),
            rotation_repository=self.key_rotation_repository,
            credential_repository=self.credential_repository,
            audit_logger=self.audit_logger,
        )
        self.partner_access_service = PartnerAccessService(
            partner_repository=self.partner_repository,
            user_repository=self.user_repository,
            gateway=UserGovernanceGatewayFactory.network(self.database_client),
            audit_logger=self.audit_logger,
        )
        self.service_account_service = ServiceAccountService(
            gateway=UserGovernanceGatewayFactory.service_accounts(self.database_client),
            registry_repository=self.service_account_registry_repository,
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

        self.auth_network_execution_gateway = AuthNetworkExecutionGatewayFactory.create(
            session=self.database_client,
        )

        self.identity_service = IdentityService(
            identity_repository=self.identity_repository,
            gateway=self.auth_network_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.network_explorer_service = NetworkExplorerService(
            explorer_repository=self.network_explorer_repository,
            gateway=self.auth_network_execution_gateway,
            validator=self.auth_network_validator,
            audit_logger=self.audit_logger,
        )

        self.audit_event_service = AuditService(
            audit_repository=self.audit_event_repository,
            gateway=self.auth_network_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.auth_network_service_principal_service = ServicePrincipalService(
            service_principal_repository=self.auth_network_service_principal_repository,
            gateway=self.auth_network_execution_gateway,
            validator=self.auth_network_validator,
            audit_logger=self.audit_logger,
        )

        self.session_security_service = SessionSecurityService(
            session_repository=self.auth_network_session_repository,
            gateway=self.auth_network_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.auth_network_compliance_service = ComplianceService(
            policy_repository=self.network_policy_repository,
            gateway=self.auth_network_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.monitoring_execution_gateway = MonitoringExecutorFactory.create(
            session=self.database_client,
        )

        self.rbac_drift_service = RbacDriftService(
            finding_repository=self.monitoring_drift_repository,
            role_repository=self.role_repository,
            reconciliation_service=self.reconciliation_service,
            gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.task_monitoring_service = TaskMonitoringService(
            task_repository=self.monitoring_task_repository,
            gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.alert_monitoring_service = AlertMonitoringService(
            alert_repository=self.monitoring_alert_repository,
            gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.data_ingestion_service = DataIngestionService(
            ingestion_repository=self.monitoring_ingestion_repository,
            gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.trust_center_service = TrustCenterService(
            trust_center_repository=self.monitoring_trust_center_repository,
            gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.access_history_service = AccessHistoryService(
            access_history_repository=self.monitoring_access_history_repository,
            gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.login_history_service = LoginHistoryService(
            anomaly_repository=self.monitoring_login_anomaly_repository,
            auth_network_gateway=self.auth_network_execution_gateway,
            monitoring_gateway=self.monitoring_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.notification_service = NotificationService(
            channel_repository=self.monitoring_notification_repository,
            webhook_sender=WebhookSender(),
            audit_logger=self.audit_logger,
        )

        self.monitoring_config_service = MonitoringConfigService(
            config_repository=self.monitoring_config_repository,
            audit_logger=self.audit_logger,
        )

        self.monitoring_dashboard_service = MonitoringDashboardService(
            config_repository=self.monitoring_config_repository,
            read_sources=DashboardReadSources(
                drift=self.monitoring_drift_repository,
                tasks=self.monitoring_task_repository,
                ingestion=self.monitoring_ingestion_repository,
                notifications=self.monitoring_notification_repository,
            ),
            trust_center_service=self.trust_center_service,
            login_history_service=self.login_history_service,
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

        self.migration_studio_service = MigrationStudioService(
            executor=self.rbac_execution_gateway,
            audit_logger=self.audit_logger,
        )

        self.data_governance_template_service = DataGovernanceTemplateService(
            template_repo=self.template_repository,
            document_repo=self.compliance_document_repository,
            audit_repo=self.template_audit_repository,
            validator=self.template_validator,
            audit_logger=self.audit_logger,
        )


@lru_cache(maxsize=1)
def get_container() -> ServiceContainer:
    """Get the global service container.

    ``lru_cache`` provides single-instance behaviour without mutable module
    state: the first call constructs the container, and every later call
    returns it. Call ``get_container.cache_clear()`` to drop it for tests or a
    configuration reload.
    """
    return ServiceContainer()

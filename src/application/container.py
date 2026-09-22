"""Dependency Injection Container - Wires all dependencies"""

from typing import Dict, Callable, Any, Optional
import logging
import streamlit as st
from src.domain.rbac.contracts import RBACExecutionGateway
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
from src.domain.monitoring.rbac_drift_service import RbacDriftService
from src.domain.monitoring.task_monitoring_service import TaskMonitoringService
from src.domain.monitoring.alert_monitoring_service import AlertMonitoringService
from src.domain.monitoring.data_ingestion_service import DataIngestionService
from src.domain.monitoring.trust_center_service import TrustCenterService
from src.domain.monitoring.access_history_service import AccessHistoryService
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.notification_service import (
    NotificationService as MonitoringNotificationService,
)
from src.domain.monitoring.monitoring_config_service import MonitoringConfigService
from src.domain.monitoring.webhook_sender import WebhookSender
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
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
from src.infrastructure.rbac.rbac_repository import RoleRepositoryImpl, RoleBindingRepositoryImpl
from src.infrastructure.rbac.governance_repository import GovernanceRepositoryImpl
from src.infrastructure.settings.settings_repository import SettingsRepository
from src.infrastructure.rls.rls_repository import (
    RLSPolicyRepositoryImpl,
    RLSAssignmentRepositoryImpl,
)
from src.infrastructure.sod.sod_repository import (
    SoDConstraintRepositoryImpl,
    SoDViolationRepositoryImpl,
)
from src.infrastructure.user.user_repository import (
    UserRepositoryImpl,
    AuthPolicyRepositoryImpl,
    PartnerAccessRepositoryImpl,
    UserCredentialRepositoryImpl,
    SCIMRepositoryImpl,
)
from src.infrastructure.user.user_governance_repository import (
    KeyRotationRepositoryImpl,
    OffboardingCaseRepositoryImpl,
    ProvisioningRequestRepositoryImpl,
    ServiceAccountRegistryRepositoryImpl,
    SoDExceptionRequestRepositoryImpl,
)
from src.infrastructure.user.user_governance_gateway_factory import UserGovernanceGatewayFactory
from src.infrastructure.integrations.integrations_repository import (
    IntegrationRepositoryImpl,
    IntegrationLogRepositoryImpl,
)
from src.infrastructure.auth_network.auth_network_repository import (
    PolicyRepositoryImpl,
    IPWhitelistRepositoryImpl,
)
from src.infrastructure.templates.templates_repository import (
    TemplateRepositoryImpl,
    ComplianceDocumentRepositoryImpl,
    AuditRepositoryImpl,
)
from src.infrastructure.monitoring.rbac_drift_repository import RbacDriftRepositoryImpl
from src.infrastructure.monitoring.task_repository import TaskRepositoryImpl
from src.infrastructure.monitoring.alert_repository import (
    AlertRepositoryImpl as MonitoringAlertRepositoryImpl,
)
from src.infrastructure.monitoring.ingestion_repository import IngestionRepositoryImpl
from src.infrastructure.monitoring.trust_center_repository import TrustCenterRepositoryImpl
from src.infrastructure.monitoring.access_history_repository import (
    AccessHistoryRepositoryImpl,
)
from src.infrastructure.monitoring.login_anomaly_repository import (
    LoginAnomalyRepositoryImpl,
)
from src.infrastructure.monitoring.notification_channel_repository import (
    NotificationChannelRepositoryImpl,
)
from src.infrastructure.monitoring.monitoring_config_repository import (
    MonitoringConfigRepositoryImpl,
)
from src.infrastructure.monitoring.monitoring_executor_factory import (
    MonitoringExecutorFactory,
)
from src.infrastructure.auth_network.auth_network_executor_factory import (
    AuthNetworkExecutionGatewayFactory,
)
from src.infrastructure.health_checks.health_checks_repository import (
    HealthScanRepositoryImpl,
    ViolationRepositoryImpl,
)
from src.infrastructure.data_governance.data_governance_repository import (
    AssetRepositoryImpl,
    LineageRepositoryImpl,
    ClassificationRepositoryImpl,
    QualityMetricRepositoryImpl,
)
from src.infrastructure.migration.migration_repository import (
    PlanRepositoryImpl,
    AssessmentRepositoryImpl,
)
from src.infrastructure.persistence.audit_logger import StreamlitAuditLogger
from src.infrastructure.rbac.rbac_executor_factory import RBACExecutionGatewayFactory
from src.infrastructure.setup_service_factory import SetupServiceFactory
from src.application.rbac_use_cases import (
    CreateRoleUseCase,
    GrantRoleUseCase,
    RevokeRoleUseCase,
    OffboardUserUseCase,
    DeployTemplateUseCase,
)
from src.application.rls_use_cases import (
    CreatePolicyUseCase,
    AssignPolicyUseCase,
    RevokeAssignmentUseCase,
)
from src.application.sod_use_cases import (
    CreateConstraintUseCase,
    ReportViolationUseCase,
    ResolveViolationUseCase,
)
from src.application.user_use_cases import (
    CreateUserUseCase,
    AssignAuthPolicyUseCase,
    DisableUserUseCase,
)
from src.application.integrations_use_cases import (
    CreateIntegrationUseCase,
    LogIntegrationActivityUseCase,
    DeleteIntegrationUseCase,
)
from src.application.auth_network_use_cases import (
    CreateNetworkPolicyUseCase,
    CreateAuthenticationPolicyUseCase,
    ValidateComplianceUseCase,
    GetComplianceRulesUseCase,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class _NullMonitoringExecutionGateway:
    # pylint: disable=too-many-public-methods,unused-argument
    """Fallback Monitoring gateway when no database connection is available.

    Reads return empty telemetry and controls report failure rather than
    silently pretending success, mirroring ``MockRBACExecutor``'s contract.
    """

    provider: str = "none"
    session: Optional[Any] = None

    def get_task_history(self, hours: int = 24) -> list:
        """Return no task telemetry when disconnected."""
        return []

    def get_alert_history(self, hours: int = 24) -> list:
        """Return no alert telemetry when disconnected."""
        return []

    def get_pipe_usage_history(self, hours: int = 24) -> list:
        """Return no pipe usage telemetry when disconnected."""
        return []

    def get_copy_history(self, hours: int = 24) -> list:
        """Return no copy telemetry when disconnected."""
        return []

    def get_access_history(self, hours: int = 24) -> list:
        """Return no access telemetry when disconnected."""
        return []

    def get_trust_center_findings(self) -> list:
        """Return no Trust Center findings when disconnected."""
        return []

    def resume_task(self, task_name: str) -> bool:
        """Reject task control when disconnected."""
        return False

    def suspend_task(self, task_name: str) -> bool:
        """Reject task control when disconnected."""
        return False

    def execute_task(self, task_name: str) -> bool:
        """Reject task control when disconnected."""
        return False

    def resume_alert(self, alert_name: str) -> bool:
        """Reject alert control when disconnected."""
        return False

    def suspend_alert(self, alert_name: str) -> bool:
        """Reject alert control when disconnected."""
        return False

    def modify_alert_condition(self, alert_name: str, condition_sql: str) -> bool:
        """Reject alert control when disconnected."""
        return False

    def test_alert_condition(self, condition_sql: str) -> Dict[str, Any]:
        """Return an empty dry-run result when disconnected."""
        return {}

    def refresh_pipe(self, pipe_name: str) -> bool:
        """Reject pipe control when disconnected."""
        return False

    def pause_pipe(self, pipe_name: str) -> bool:
        """Reject pipe control when disconnected."""
        return False

    def resume_pipe(self, pipe_name: str) -> bool:
        """Reject pipe control when disconnected."""
        return False

    def get_managed_databases(self) -> list:
        """Return no managed databases when disconnected."""
        return []

    def get_database_roles(self) -> list:
        """Return no database roles when disconnected."""
        return []

    def get_account_role_grants(self) -> list:
        """Return no account role grants when disconnected."""
        return []

    def get_grant_revoke_ddl_history(self, hours: int = 24) -> list:
        """Return no manual-activity history when disconnected."""
        return []

    def get_sensitive_objects(self) -> list:
        """Return no sensitive objects when disconnected."""
        return []

    def block_ip_address(self, ip_address: str) -> bool:
        """Reject IP blocking when disconnected."""
        return False

    def execute_ddl(self, ddl: str) -> bool:
        """Reject DDL execution when disconnected."""
        return False


class _NullAuthNetworkExecutionGateway:  # pylint: disable=unused-argument
    """Fallback Auth/Network gateway when no database connection is available."""

    provider: str = "none"
    session: Optional[Any] = None

    def create_authentication_policy(self, ddl: str) -> bool:
        """Reject policy DDL when disconnected."""
        return False

    def attach_authentication_policy(self, ddl: str) -> bool:
        """Reject policy DDL when disconnected."""
        return False

    def create_network_policy(self, ddl: str) -> bool:
        """Reject policy DDL when disconnected."""
        return False

    def attach_network_policy(self, ddl: str) -> bool:
        """Reject policy DDL when disconnected."""
        return False

    def drop_network_policy(self, ddl: str) -> bool:
        """Reject policy DDL when disconnected."""
        return False

    def abort_session(self, ddl: str) -> bool:
        """Reject session control when disconnected."""
        return False

    def rotate_key_pair(self, ddl: str) -> bool:
        """Reject key rotation when disconnected."""
        return False

    def list_users(self) -> list:
        """Return no users when disconnected."""
        return []

    def list_network_policies(self) -> list:
        """Return no network policies when disconnected."""
        return []

    def list_authentication_policies(self) -> list:
        """Return no authentication policies when disconnected."""
        return []

    def get_login_history(self, hours: int = 24) -> list:
        """Return no login history when disconnected."""
        return []

    def get_active_sessions(self) -> list:
        """Return no active sessions when disconnected."""
        return []

    def get_query_history_ddl(self, hours: int = 24) -> list:
        """Return no DDL history when disconnected."""
        return []


class ApplicationContainer:
    """
    Dependency Injection Container.

    Manages object creation and wiring of dependencies.
    Single source of truth for all dependencies.
    """

    def __init__(self) -> None:
        """Initialize the component."""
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
            """Create or render create audit logger."""
            return StreamlitAuditLogger()

        def create_setup_service() -> SetupServiceProtocol:
            """Create or render create setup service."""
            return SetupServiceFactory.create(client=self.get('database_client'))

        self.register('database_client', create_database_client, singleton=True)
        self.register('audit_logger', create_audit_logger, singleton=True)
        self.register('setup_service', create_setup_service, singleton=True)

        # =====================================================================
        # PERSISTENCE LAYER SINGLETONS
        # =====================================================================

        def create_role_repo() -> RoleRepositoryImpl:
            """Create or render create role repo."""
            return RoleRepositoryImpl(self.get('database_client'))

        def create_binding_repo() -> RoleBindingRepositoryImpl:
            """Create or render create binding repo."""
            return RoleBindingRepositoryImpl(self.get('database_client'))

        def create_rls_policy_repo() -> RLSPolicyRepositoryImpl:
            """Create or render create rls policy repo."""
            return RLSPolicyRepositoryImpl(self.get('database_client'))

        def create_rls_assignment_repo() -> RLSAssignmentRepositoryImpl:
            """Create or render create rls assignment repo."""
            return RLSAssignmentRepositoryImpl(self.get('database_client'))

        def create_sod_constraint_repo() -> SoDConstraintRepositoryImpl:
            """Create or render create sod constraint repo."""
            return SoDConstraintRepositoryImpl(self.get('database_client'))

        def create_sod_violation_repo() -> SoDViolationRepositoryImpl:
            """Create or render create sod violation repo."""
            return SoDViolationRepositoryImpl(self.get('database_client'))

        def create_user_repo() -> UserRepositoryImpl:
            """Create or render create user repo."""
            return UserRepositoryImpl(self.get('database_client'))

        def create_auth_policy_repo() -> AuthPolicyRepositoryImpl:
            """Create or render create auth policy repo."""
            return AuthPolicyRepositoryImpl(self.get('database_client'))

        def create_partner_repo() -> PartnerAccessRepositoryImpl:
            """Create or render create partner repo."""
            return PartnerAccessRepositoryImpl(self.get('database_client'))

        def create_credential_repo() -> UserCredentialRepositoryImpl:
            """Create or render create credential repo."""
            return UserCredentialRepositoryImpl(self.get('database_client'))

        def create_scim_repo() -> SCIMRepositoryImpl:
            """Create or render create scim repo."""
            return SCIMRepositoryImpl(self.get('database_client'))

        def create_integration_repo() -> IntegrationRepositoryImpl:
            """Create or render create integration repo."""
            return IntegrationRepositoryImpl(self.get('database_client'))

        def create_integration_log_repo() -> IntegrationLogRepositoryImpl:
            """Create or render create integration log repo."""
            return IntegrationLogRepositoryImpl(self.get('database_client'))

        def create_auth_network_policy_repo() -> PolicyRepositoryImpl:
            """Create or render create auth network policy repo."""
            return PolicyRepositoryImpl(self.get('database_client'))

        def create_ip_whitelist_repo() -> IPWhitelistRepositoryImpl:
            """Create or render create ip whitelist repo."""
            return IPWhitelistRepositoryImpl(self.get('database_client'))

        def create_template_repo() -> TemplateRepositoryImpl:
            """Create or render create template repo."""
            return TemplateRepositoryImpl(self.get('database_client'))

        def create_document_repo() -> ComplianceDocumentRepositoryImpl:
            """Create or render create document repo."""
            return ComplianceDocumentRepositoryImpl(self.get('database_client'))

        def create_audit_repo() -> AuditRepositoryImpl:
            """Create or render create audit repo."""
            return AuditRepositoryImpl(self.get('database_client'))

        def create_monitoring_drift_repo() -> RbacDriftRepositoryImpl:
            """Create or render create monitoring drift repo."""
            return RbacDriftRepositoryImpl(self.get('database_client'))

        def create_monitoring_task_repo() -> TaskRepositoryImpl:
            """Create or render create monitoring task repo."""
            return TaskRepositoryImpl(self.get('database_client'))

        def create_monitoring_alert_repo() -> MonitoringAlertRepositoryImpl:
            """Create or render create monitoring alert repo."""
            return MonitoringAlertRepositoryImpl(self.get('database_client'))

        def create_monitoring_ingestion_repo() -> IngestionRepositoryImpl:
            """Create or render create monitoring ingestion repo."""
            return IngestionRepositoryImpl(self.get('database_client'))

        def create_monitoring_trust_center_repo() -> TrustCenterRepositoryImpl:
            """Create or render create monitoring trust center repo."""
            return TrustCenterRepositoryImpl(self.get('database_client'))

        def create_monitoring_access_history_repo() -> AccessHistoryRepositoryImpl:
            """Create or render create monitoring access history repo."""
            return AccessHistoryRepositoryImpl(self.get('database_client'))

        def create_monitoring_login_anomaly_repo() -> LoginAnomalyRepositoryImpl:
            """Create or render create monitoring login anomaly repo."""
            return LoginAnomalyRepositoryImpl(self.get('database_client'))

        def create_monitoring_notification_repo() -> NotificationChannelRepositoryImpl:
            """Create or render create monitoring notification repo."""
            return NotificationChannelRepositoryImpl(self.get('database_client'))

        def create_monitoring_config_repo() -> MonitoringConfigRepositoryImpl:
            """Create or render create monitoring config repo."""
            return MonitoringConfigRepositoryImpl(self.get('database_client'))

        def create_health_scan_repo() -> HealthScanRepositoryImpl:
            """Create or render create health scan repo."""
            return HealthScanRepositoryImpl(self.get('database_client'))

        def create_violation_repo() -> ViolationRepositoryImpl:
            """Create or render create violation repo."""
            return ViolationRepositoryImpl(self.get('database_client'))

        def create_asset_repo() -> AssetRepositoryImpl:
            """Create or render create asset repo."""
            return AssetRepositoryImpl(self.get('database_client'))

        def create_lineage_repo() -> LineageRepositoryImpl:
            """Create or render create lineage repo."""
            return LineageRepositoryImpl(self.get('database_client'))

        def create_classification_repo() -> ClassificationRepositoryImpl:
            """Create or render create classification repo."""
            return ClassificationRepositoryImpl(self.get('database_client'))

        def create_quality_metric_repo() -> QualityMetricRepositoryImpl:
            """Create or render create quality metric repo."""
            return QualityMetricRepositoryImpl(self.get('database_client'))

        def create_migration_plan_repo() -> PlanRepositoryImpl:
            """Create or render create migration plan repo."""
            return PlanRepositoryImpl(self.get('database_client'))

        def create_assessment_repo() -> AssessmentRepositoryImpl:
            """Create or render create assessment repo."""
            return AssessmentRepositoryImpl(self.get('database_client'))

        def create_governance_repo() -> GovernanceRepositoryImpl:
            # The gateway supplies provider-specific catalog inspection
            """Create or render create governance repo."""
            return GovernanceRepositoryImpl(
                self.get('database_client'), gateway=self.get('rbac_executor')
            )

        def create_settings_repo() -> SettingsRepository:
            """Create or render create settings repo."""
            return SettingsRepository(self.get('database_client'))

        def create_provisioning_request_repo() -> ProvisioningRequestRepositoryImpl:
            """Create or render create provisioning request repo."""
            return ProvisioningRequestRepositoryImpl(self.get('database_client'))

        def create_sod_exception_repo() -> SoDExceptionRequestRepositoryImpl:
            """Create or render create sod exception repo."""
            return SoDExceptionRequestRepositoryImpl(self.get('database_client'))

        def create_offboarding_case_repo() -> OffboardingCaseRepositoryImpl:
            """Create or render create offboarding case repo."""
            return OffboardingCaseRepositoryImpl(self.get('database_client'))

        def create_key_rotation_repo() -> KeyRotationRepositoryImpl:
            """Create or render create key rotation repo."""
            return KeyRotationRepositoryImpl(self.get('database_client'))

        def create_service_account_registry_repo() -> ServiceAccountRegistryRepositoryImpl:
            """Create or render create service account registry repo."""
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
        self.register(
            'auth_network_policy_repository', create_auth_network_policy_repo, singleton=True)
        self.register('ip_whitelist_repository', create_ip_whitelist_repo, singleton=True)
        self.register('template_repository', create_template_repo, singleton=True)
        self.register('document_repository', create_document_repo, singleton=True)
        self.register('audit_repository', create_audit_repo, singleton=True)
        self.register(
            'monitoring_drift_repository', create_monitoring_drift_repo, singleton=True)
        self.register('monitoring_task_repository', create_monitoring_task_repo, singleton=True)
        self.register(
            'monitoring_alert_repository', create_monitoring_alert_repo, singleton=True)
        self.register(
            'monitoring_ingestion_repository', create_monitoring_ingestion_repo, singleton=True)
        self.register(
            'monitoring_trust_center_repository',
            create_monitoring_trust_center_repo,
            singleton=True,
        )
        self.register(
            'monitoring_access_history_repository',
            create_monitoring_access_history_repo,
            singleton=True,
        )
        self.register(
            'monitoring_login_anomaly_repository',
            create_monitoring_login_anomaly_repo,
            singleton=True,
        )
        self.register(
            'monitoring_notification_repository',
            create_monitoring_notification_repo,
            singleton=True,
        )
        self.register(
            'monitoring_config_repository', create_monitoring_config_repo, singleton=True)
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
        self.register(
            'provisioning_request_repository', create_provisioning_request_repo, singleton=True)
        self.register('sod_exception_repository', create_sod_exception_repo, singleton=True)
        self.register('offboarding_case_repository', create_offboarding_case_repo, singleton=True)
        self.register('key_rotation_repository', create_key_rotation_repo, singleton=True)
        self.register(
            'service_account_registry_repository',
            create_service_account_registry_repo,
            singleton=True,
        )

        # =====================================================================
        # VALIDATORS SINGLETONS
        # =====================================================================

        def create_rbac_validator() -> RBACValidator:
            """Create or render create rbac validator."""
            return RBACValidator(role_repository=self.get('role_repository'))

        def create_auth_network_validator() -> AuthNetworkValidator:
            """Create or render create auth network validator."""
            return AuthNetworkValidator()

        def create_rls_validator() -> RLSValidator:
            """Create or render create rls validator."""
            return RLSValidator()

        def create_sod_validator() -> SoDValidator:
            """Create or render create sod validator."""
            return SoDValidator()

        def create_user_validator() -> UserValidator:
            """Create or render create user validator."""
            return UserValidator()

        def create_integration_validator() -> IntegrationValidator:
            """Create or render create integration validator."""
            return IntegrationValidator()

        def create_template_validator() -> TemplateValidator:
            """Create or render create template validator."""
            return TemplateValidator()

        def create_health_check_validator() -> HealthCheckValidatorImpl:
            """Create or render create health check validator."""
            return HealthCheckValidatorImpl()

        def create_data_governance_validator() -> DataGovernanceValidator:
            """Create or render create data governance validator."""
            return DataGovernanceValidator()

        def create_migration_validator() -> MigrationValidator:
            """Create or render create migration validator."""
            return MigrationValidator()

        self.register('rbac_validator', create_rbac_validator, singleton=True)
        self.register('rls_validator', create_rls_validator, singleton=True)
        self.register('sod_validator', create_sod_validator, singleton=True)
        self.register('user_validator', create_user_validator, singleton=True)
        self.register('integration_validator', create_integration_validator, singleton=True)
        self.register('auth_network_validator', create_auth_network_validator, singleton=True)
        self.register('template_validator', create_template_validator, singleton=True)
        self.register('health_check_validator', create_health_check_validator, singleton=True)
        self.register('data_governance_validator', create_data_governance_validator, singleton=True)
        self.register('migration_validator', create_migration_validator, singleton=True)

        # =====================================================================
        # DOMAIN SERVICES SINGLETONS
        # =====================================================================

        def create_rbac_executor() -> RBACExecutionGateway:
            # Define MockRBACExecutor as fallback only if real connection fails
            """Create or render create rbac executor."""
            class MockRBACExecutor:
                """Fallback executor when Snowflake connection is unavailable"""
                provider: str = "mock"
                session: Optional[Any] = None

                def __init__(self):
                    """Initialize the component."""
                    self.session = None

                @staticmethod
                def _unsupported(operation: str, *arguments: Any) -> bool:
                    """Reject mutations when no provider executor is available."""
                    details = ", ".join(repr(argument) for argument in arguments)
                    raise NotImplementedError(
                        f"Cannot execute {operation}({details}) without a database connection."
                    )

                def create_account_role(self, role_name: str, comment: str = "") -> bool:
                    """Create or render create account role."""
                    return self._unsupported("create_account_role", role_name, comment)
                def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
                    """Apply the grant role to role operation."""
                    return self._unsupported("grant_role_to_role", parent_role, child_role)
                def grant_role_to_user(self, role_name: str, user_name: str) -> bool:
                    """Apply the grant role to user operation."""
                    return self._unsupported("grant_role_to_user", role_name, user_name)
                def revoke_role_from_user(self, role_name: str, user_name: str) -> bool:
                    """Apply the revoke role from user operation."""
                    return self._unsupported("revoke_role_from_user", role_name, user_name)
                def revoke_role_from_role(self, parent_role: str, child_role: str) -> bool:
                    """Apply the revoke role from role operation."""
                    return self._unsupported("revoke_role_from_role", parent_role, child_role)
                def delete_role(self, role_name: str) -> bool:
                    """Apply the delete role operation."""
                    return self._unsupported("delete_role", role_name)
                def get_provider_roles(self) -> list:
                    """Return get provider roles."""
                    return []
                def get_actual_role_hierarchy(self) -> Dict[str, list]:
                    """Return get actual role hierarchy."""
                    return {}
                def list_databases(self) -> list:
                    """Return list databases."""
                    return []
                def list_schemas(self, database_name: str) -> list:
                    """Return list schemas."""
                    return []
                def list_tables(self, database_name: str, schema_name: str) -> list:
                    """Return list tables."""
                    return []
                def list_columns(
                        self, database_name: str, schema_name: str, table_name: str) -> list:
                    """Return list columns."""
                    return []

            # Try to create a real provider executor, fall back to mock only if connection fails
            try:
                return RBACExecutionGatewayFactory.create(
                    session=self.get('database_client'),
                    role_repo=self.get('role_repository'),
                )
            except (AppError, ValueError) as e:
                # AppError covers a translated connection/driver failure;
                # ValueError is the factory rejecting an unsupported provider.
                # No real database connection available - use fallback executor
                print(f"⚠️  No {resolve_provider()} connection available: {str(e)}")
                print("    Using fallback executor - operations will not persist to the database")
                return MockRBACExecutor()

        def create_rbac_service() -> RBACService:
            """Create or render create rbac service."""
            return RBACService(
                role_repository=self.get('role_repository'),
                binding_repository=self.get('binding_repository'),
                validator=self.get('rbac_validator'),
                audit_logger=self.get('audit_logger'),
                executor=self.get('rbac_executor'),
            )

        def create_offboarding_service() -> OffboardingService:
            """Create or render create offboarding service."""
            return OffboardingService(
                binding_repository=self.get('binding_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_reconciliation_service() -> ReconciliationService:
            """Create or render create reconciliation service."""
            return ReconciliationService(
                role_repository=self.get('role_repository'),
                executor=self.get('rbac_executor'),
            )

        def create_template_service() -> TemplateService:
            """Create or render create template service."""
            return TemplateService(
                role_repository=self.get('role_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_hierarchy_visualization_service() -> HierarchyVisualizationService:
            """Create or render create hierarchy visualization service."""
            return HierarchyVisualizationService(
                role_repository=self.get('role_repository'),
                executor=self.get('rbac_executor'),
            )

        def create_expiration_service() -> ExpirationService:
            """Create or render create expiration service."""
            return ExpirationService(
                binding_repository=self.get('binding_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_auth_network_service() -> AuthNetworkSecurityService:
            """Create or render create auth network service."""
            return AuthNetworkSecurityService(
                policy_repository=self.get('auth_network_policy_repository'),
                validator=self.get('auth_network_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_settings_service() -> SettingsService:
            """Create or render create settings service."""
            return SettingsService(
                repository=self.get('settings_repository'),
            )

        def create_rls_service() -> RLSService:
            """Create or render create rls service."""
            return RLSService(
                policy_repository=self.get('rls_policy_repository'),
                assignment_repository=self.get('rls_assignment_repository'),
                validator=self.get('rls_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_sod_service() -> SoDService:
            """Create or render create sod service."""
            return SoDService(
                constraint_repository=self.get('sod_constraint_repository'),
                violation_repository=self.get('sod_violation_repository'),
                validator=self.get('sod_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_user_service() -> UserService:
            """Create or render create user service."""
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
            """Create or render create provisioning service."""
            return ProvisioningService(
                gateway=UserGovernanceGatewayFactory.provisioning(self.get('database_client')),
                request_repository=self.get('provisioning_request_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_role_assignment_service() -> RoleAssignmentService:
            """Create or render create role assignment service."""
            return RoleAssignmentService(
                binding_repository=self.get('binding_repository'),
                constraint_repository=self.get('sod_constraint_repository'),
                exception_repository=self.get('sod_exception_repository'),
                executor=self.get('rbac_executor'),
                audit_logger=self.get('audit_logger'),
            )

        def create_offboarding_lifecycle_service() -> OffboardingLifecycleService:
            """Create or render create offboarding lifecycle service."""
            return OffboardingLifecycleService(
                gateway=UserGovernanceGatewayFactory.lifecycle(self.get('database_client')),
                case_repository=self.get('offboarding_case_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_credential_governance_service() -> CredentialGovernanceService:
            """Create or render create credential governance service."""
            return CredentialGovernanceService(
                gateway=UserGovernanceGatewayFactory.credentials(self.get('database_client')),
                rotation_repository=self.get('key_rotation_repository'),
                credential_repository=self.get('credential_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_partner_access_service() -> PartnerAccessService:
            """Create or render create partner access service."""
            return PartnerAccessService(
                partner_repository=self.get('partner_repository'),
                user_repository=self.get('user_repository'),
                gateway=UserGovernanceGatewayFactory.network(self.get('database_client')),
                audit_logger=self.get('audit_logger'),
            )

        def create_service_account_service() -> ServiceAccountService:
            """Create or render create service account service."""
            return ServiceAccountService(
                gateway=UserGovernanceGatewayFactory.service_accounts(self.get('database_client')),
                registry_repository=self.get('service_account_registry_repository'),
                audit_logger=self.get('audit_logger'),
            )

        def create_integration_service() -> IntegrationService:
            """Create or render create integration service."""
            return IntegrationService(
                integration_repository=self.get('integration_repository'),
                log_repository=self.get('integration_log_repository'),
                validator=self.get('integration_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_template_service_data_governance() -> TemplateServiceDataGovernance:
            """Create or render create template service data governance."""
            return TemplateServiceDataGovernance(
                template_repo=self.get('template_repository'),
                document_repo=self.get('document_repository'),
                audit_repo=self.get('audit_repository'),
                validator=self.get('template_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_monitoring_execution_gateway() -> Any:
            """Create the Monitoring execution gateway, falling back if unavailable."""
            try:
                return MonitoringExecutorFactory.create(session=self.get('database_client'))
            except (AppError, ValueError) as e:
                print(f"⚠️  No monitoring gateway connection available: {str(e)}")
                return _NullMonitoringExecutionGateway()

        def create_monitoring_auth_network_gateway() -> AuthNetworkExecutionGateway:
            """Create the Auth/Network gateway Login History reuses, with a fallback."""
            try:
                return AuthNetworkExecutionGatewayFactory.create(
                    session=self.get('database_client'),
                )
            except (AppError, ValueError) as e:
                print(f"⚠️  No auth/network gateway connection available: {str(e)}")
                return _NullAuthNetworkExecutionGateway()

        def create_rbac_drift_service() -> RbacDriftService:
            """Create or render create RBAC drift service."""
            return RbacDriftService(
                finding_repository=self.get('monitoring_drift_repository'),
                role_repository=self.get('role_repository'),
                reconciliation_service=self.get('reconciliation_service'),
                gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_task_monitoring_service() -> TaskMonitoringService:
            """Create or render create task monitoring service."""
            return TaskMonitoringService(
                task_repository=self.get('monitoring_task_repository'),
                gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_alert_monitoring_service() -> AlertMonitoringService:
            """Create or render create alert monitoring service."""
            return AlertMonitoringService(
                alert_repository=self.get('monitoring_alert_repository'),
                gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_data_ingestion_service() -> DataIngestionService:
            """Create or render create data ingestion service."""
            return DataIngestionService(
                ingestion_repository=self.get('monitoring_ingestion_repository'),
                gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_trust_center_service() -> TrustCenterService:
            """Create or render create trust center service."""
            return TrustCenterService(
                trust_center_repository=self.get('monitoring_trust_center_repository'),
                gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_access_history_service() -> AccessHistoryService:
            """Create or render create access history service."""
            return AccessHistoryService(
                access_history_repository=self.get('monitoring_access_history_repository'),
                gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_login_history_service() -> LoginHistoryService:
            """Create or render create login history service."""
            return LoginHistoryService(
                anomaly_repository=self.get('monitoring_login_anomaly_repository'),
                auth_network_gateway=self.get('monitoring_auth_network_gateway'),
                monitoring_gateway=self.get('monitoring_execution_gateway'),
                audit_logger=self.get('audit_logger'),
            )

        def create_monitoring_notification_service() -> MonitoringNotificationService:
            """Create or render create notification service (Monitoring)."""
            return MonitoringNotificationService(
                channel_repository=self.get('monitoring_notification_repository'),
                webhook_sender=WebhookSender(),
                audit_logger=self.get('audit_logger'),
            )

        def create_monitoring_config_service() -> MonitoringConfigService:
            """Create or render create monitoring config service."""
            return MonitoringConfigService(
                config_repository=self.get('monitoring_config_repository'),
                drift_repository=self.get('monitoring_drift_repository'),
                task_repository=self.get('monitoring_task_repository'),
                alert_repository=self.get('monitoring_alert_repository'),
                ingestion_repository=self.get('monitoring_ingestion_repository'),
                notification_repository=self.get('monitoring_notification_repository'),
                trust_center_service=self.get('trust_center_service'),
                login_history_service=self.get('login_history_service'),
                audit_logger=self.get('audit_logger'),
            )

        def create_health_check_service() -> HealthCheckService:
            """Create or render create health check service."""
            return HealthCheckService(
                scan_repository=self.get('health_scan_repository'),
                violation_repository=self.get('violation_repository'),
                validator=self.get('health_check_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_data_governance_service() -> DataGovernanceService:
            """Create or render create data governance service."""
            return DataGovernanceService(
                asset_repo=self.get('asset_repository'),
                lineage_repo=self.get('lineage_repository'),
                classification_repo=self.get('classification_repository'),
                quality_repo=self.get('quality_metric_repository'),
                validator=self.get('data_governance_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_migration_service() -> MigrationService:
            """Create or render create migration service."""
            return MigrationService(
                plan_repository=self.get('migration_plan_repository'),
                validator=self.get('migration_validator'),
                audit_logger=self.get('audit_logger'),
            )

        def create_audit_service() -> AuditService:
            """Create or render create audit service."""
            return AuditService(audit_logger=self.get('audit_logger'))

        def create_notification_service() -> NotificationService:
            """Create or render create notification service."""
            return NotificationService(audit_logger=self.get('audit_logger'))

        def create_database_role_service() -> DatabaseRoleServiceImpl:
            """Create or render create database role service."""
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
        self.register(
            'hierarchy_visualization_service',
            create_hierarchy_visualization_service,
            singleton=True,
        )
        self.register('expiration_service', create_expiration_service, singleton=True)
        self.register('rls_service', create_rls_service, singleton=True)
        self.register('sod_service', create_sod_service, singleton=True)
        self.register('user_service', create_user_service, singleton=True)
        self.register('provisioning_service', create_provisioning_service, singleton=True)
        self.register('role_assignment_service', create_role_assignment_service, singleton=True)
        self.register(
            'offboarding_lifecycle_service', create_offboarding_lifecycle_service, singleton=True)
        self.register(
            'credential_governance_service', create_credential_governance_service, singleton=True)
        self.register('partner_access_service', create_partner_access_service, singleton=True)
        self.register('service_account_service', create_service_account_service, singleton=True)
        self.register('integration_service', create_integration_service, singleton=True)
        self.register('auth_network_service', create_auth_network_service, singleton=True)
        self.register(
            'template_service_data_governance',
            create_template_service_data_governance,
            singleton=True,
        )
        self.register(
            'monitoring_execution_gateway', create_monitoring_execution_gateway, singleton=True)
        self.register(
            'monitoring_auth_network_gateway',
            create_monitoring_auth_network_gateway,
            singleton=True,
        )
        self.register('rbac_drift_service', create_rbac_drift_service, singleton=True)
        self.register(
            'task_monitoring_service', create_task_monitoring_service, singleton=True)
        self.register(
            'alert_monitoring_service', create_alert_monitoring_service, singleton=True)
        self.register(
            'data_ingestion_service', create_data_ingestion_service, singleton=True)
        self.register('trust_center_service', create_trust_center_service, singleton=True)
        self.register(
            'access_history_service', create_access_history_service, singleton=True)
        self.register('login_history_service', create_login_history_service, singleton=True)
        self.register(
            'monitoring_notification_service',
            create_monitoring_notification_service,
            singleton=True,
        )
        self.register(
            'monitoring_config_service', create_monitoring_config_service, singleton=True)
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
            """Create or render create role use case."""
            return CreateRoleUseCase(self.get('rbac_service'))

        def create_network_policy_use_case() -> CreateNetworkPolicyUseCase:
            """Create or render create network policy use case."""
            return CreateNetworkPolicyUseCase(self.get('auth_network_service'))

        def create_auth_policy_use_case() -> CreateAuthenticationPolicyUseCase:
            """Create or render create auth policy use case."""
            return CreateAuthenticationPolicyUseCase(self.get('auth_network_service'))

        def validate_compliance_use_case() -> ValidateComplianceUseCase:
            """Execute the validate compliance use case operation."""
            return ValidateComplianceUseCase(self.get('auth_network_service'))

        def get_compliance_rules_use_case() -> GetComplianceRulesUseCase:
            """Return get compliance rules use case."""
            return GetComplianceRulesUseCase(self.get('auth_network_service'))

        def grant_role_use_case() -> GrantRoleUseCase:
            """Apply the grant role use case operation."""
            return GrantRoleUseCase(self.get('rbac_service'))

        def revoke_role_use_case() -> RevokeRoleUseCase:
            """Apply the revoke role use case operation."""
            return RevokeRoleUseCase(self.get('rbac_service'))

        def offboard_user_use_case() -> OffboardUserUseCase:
            """Execute the offboard user use case operation."""
            return OffboardUserUseCase(self.get('offboarding_service'))

        def deploy_template_use_case() -> DeployTemplateUseCase:
            """Execute the deploy template use case operation."""
            return DeployTemplateUseCase(self.get('template_service'))

        def create_policy_use_case() -> CreatePolicyUseCase:
            """Create or render create policy use case."""
            return CreatePolicyUseCase(self.get('rls_service'))

        def assign_policy_use_case() -> AssignPolicyUseCase:
            """Apply the assign policy use case operation."""
            return AssignPolicyUseCase(self.get('rls_service'))

        def revoke_assignment_use_case() -> RevokeAssignmentUseCase:
            """Apply the revoke assignment use case operation."""
            return RevokeAssignmentUseCase(self.get('rls_service'))

        def create_constraint_use_case() -> CreateConstraintUseCase:
            """Create or render create constraint use case."""
            return CreateConstraintUseCase(self.get('sod_service'))

        def report_violation_use_case() -> ReportViolationUseCase:
            """Execute the report violation use case operation."""
            return ReportViolationUseCase(self.get('sod_service'))

        def resolve_violation_use_case() -> ResolveViolationUseCase:
            """Execute the resolve violation use case operation."""
            return ResolveViolationUseCase(self.get('sod_service'))

        def create_user_use_case() -> CreateUserUseCase:
            """Create or render create user use case."""
            return CreateUserUseCase(self.get('user_service'))

        def assign_auth_policy_use_case() -> AssignAuthPolicyUseCase:
            """Apply the assign auth policy use case operation."""
            return AssignAuthPolicyUseCase(self.get('user_service'))

        def disable_user_use_case() -> DisableUserUseCase:
            """Execute the disable user use case operation."""
            return DisableUserUseCase(self.get('user_service'))

        def create_integration_use_case() -> CreateIntegrationUseCase:
            """Create or render create integration use case."""
            return CreateIntegrationUseCase(self.get('integration_service'))

        def log_integration_activity_use_case() -> LogIntegrationActivityUseCase:
            """Execute the log integration activity use case operation."""
            return LogIntegrationActivityUseCase(self.get('integration_service'))

        def delete_integration_use_case() -> DeleteIntegrationUseCase:
            """Apply the delete integration use case operation."""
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
        self.register(
            'log_integration_activity_use_case', log_integration_activity_use_case, singleton=True)
        self.register('delete_integration_use_case', delete_integration_use_case, singleton=True)
        self.register(
            'create_network_policy_use_case', create_network_policy_use_case, singleton=True)
        self.register('create_auth_policy_use_case', create_auth_policy_use_case, singleton=True)
        self.register(
            'validate_compliance_use_case',
            validate_compliance_use_case,
            singleton=True,
        )
        self.register(
            'get_compliance_rules_use_case', get_compliance_rules_use_case, singleton=True)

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

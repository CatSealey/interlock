"""FastAPI dependencies for InterLock API"""

from src.api.container import get_container
from src.domain.auth_network.audit_service import AuditService
from src.domain.auth_network.compliance_service import ComplianceService
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.auth_network.identity_service import IdentityService
from src.domain.auth_network.network_explorer_service import NetworkExplorerService
from src.domain.auth_network.service_principal_service import ServicePrincipalService
from src.domain.auth_network.services import AuthNetworkSecurityService
from src.domain.auth_network.session_security_service import SessionSecurityService
from src.domain.column_level_security.services import CLSService
from src.domain.data_governance.services import DataGovernanceService
from src.domain.health_checks.services import HealthCheckService
from src.domain.integrations.services import IntegrationService
from src.domain.migration.services import MigrationService
from src.domain.monitoring.access_history_service import AccessHistoryService
from src.domain.monitoring.alert_monitoring_service import AlertMonitoringService
from src.domain.monitoring.data_ingestion_service import DataIngestionService
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.monitoring_config_service import MonitoringConfigService
from src.domain.monitoring.monitoring_dashboard_service import MonitoringDashboardService
from src.domain.monitoring.notification_service import NotificationService
from src.domain.monitoring.rbac_drift_service import RbacDriftService
from src.domain.monitoring.task_monitoring_service import TaskMonitoringService
from src.domain.monitoring.trust_center_service import TrustCenterService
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
from src.domain.rbac.services import RBACService
from src.domain.rbac.template_service import TemplateService
from src.domain.rls.services import RLSService
from src.domain.security_governance.services import SecurityGovernanceService
from src.domain.settings.services import SettingsService
from src.domain.sod.services import SoDService
from src.domain.templates.services import (
    TemplateService as DataGovernanceTemplateService,
)
from src.domain.user.credential_governance_service import CredentialGovernanceService
from src.domain.user.offboarding_lifecycle_service import OffboardingLifecycleService
from src.domain.user.partner_access_service import PartnerAccessService
from src.domain.user.provisioning_service import ProvisioningService
from src.domain.user.role_assignment_service import RoleAssignmentService
from src.domain.user.service_account_service import ServiceAccountService
from src.domain.user.services import UserService
from src.infrastructure.ports.setup_service import SetupServiceProtocol

# ============================================================================
# DEPENDENCY OVERRIDES FOR FASTAPI
# ============================================================================

async def get_setup_service() -> SetupServiceProtocol:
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


async def get_hierarchy_visualization_service() -> HierarchyVisualizationService:
    """FastAPI dependency for HierarchyVisualizationService"""
    return get_container().hierarchy_visualization_service


async def get_mutation_service() -> MutationService:
    """FastAPI dependency for durable RBAC mutation staging."""
    return get_container().mutation_service


async def get_rls_service() -> RLSService:
    """FastAPI dependency for RLSService"""
    return get_container().rls_service


async def get_cls_service() -> CLSService:
    """FastAPI dependency for CLSService."""
    return get_container().cls_service


async def get_security_governance_service() -> SecurityGovernanceService:
    """FastAPI dependency for tag and review governance."""
    return get_container().security_governance_service


async def get_sod_service() -> SoDService:
    """FastAPI dependency for SoDService"""
    return get_container().sod_service


async def get_user_service() -> UserService:
    """FastAPI dependency for UserService"""
    return get_container().user_service


async def get_provisioning_service() -> ProvisioningService:
    """FastAPI dependency for ProvisioningService"""
    return get_container().provisioning_service


async def get_role_assignment_service() -> RoleAssignmentService:
    """FastAPI dependency for RoleAssignmentService"""
    return get_container().role_assignment_service


async def get_offboarding_lifecycle_service() -> OffboardingLifecycleService:
    """FastAPI dependency for OffboardingLifecycleService"""
    return get_container().offboarding_lifecycle_service


async def get_credential_governance_service() -> CredentialGovernanceService:
    """FastAPI dependency for CredentialGovernanceService"""
    return get_container().credential_governance_service


async def get_partner_access_service() -> PartnerAccessService:
    """FastAPI dependency for PartnerAccessService"""
    return get_container().partner_access_service


async def get_service_account_service() -> ServiceAccountService:
    """FastAPI dependency for ServiceAccountService"""
    return get_container().service_account_service


async def get_integration_service() -> IntegrationService:
    """FastAPI dependency for IntegrationService"""
    return get_container().integration_service


async def get_auth_network_service() -> AuthNetworkSecurityService:
    """FastAPI dependency for AuthNetworkSecurityService"""
    return get_container().auth_network_service


async def get_identity_service() -> IdentityService:
    """FastAPI dependency for IdentityService"""
    return get_container().identity_service


async def get_network_explorer_service() -> NetworkExplorerService:
    """FastAPI dependency for NetworkExplorerService"""
    return get_container().network_explorer_service


async def get_audit_service() -> AuditService:
    """FastAPI dependency for AuditService (Auth/Network Security)"""
    return get_container().audit_event_service


async def get_auth_network_service_principal_service() -> ServicePrincipalService:
    """FastAPI dependency for ServicePrincipalService"""
    return get_container().auth_network_service_principal_service


async def get_session_security_service() -> SessionSecurityService:
    """FastAPI dependency for SessionSecurityService"""
    return get_container().session_security_service


async def get_auth_network_compliance_service() -> ComplianceService:
    """FastAPI dependency for ComplianceService (Auth/Network Security)"""
    return get_container().auth_network_compliance_service


async def get_auth_network_execution_gateway() -> AuthNetworkExecutionGateway:
    """FastAPI dependency for AuthNetworkExecutionGateway"""
    return get_container().auth_network_execution_gateway


async def get_rbac_drift_service() -> RbacDriftService:
    """FastAPI dependency for RbacDriftService"""
    return get_container().rbac_drift_service


async def get_task_monitoring_service() -> TaskMonitoringService:
    """FastAPI dependency for TaskMonitoringService"""
    return get_container().task_monitoring_service


async def get_alert_monitoring_service() -> AlertMonitoringService:
    """FastAPI dependency for AlertMonitoringService"""
    return get_container().alert_monitoring_service


async def get_data_ingestion_service() -> DataIngestionService:
    """FastAPI dependency for DataIngestionService"""
    return get_container().data_ingestion_service


async def get_trust_center_service() -> TrustCenterService:
    """FastAPI dependency for TrustCenterService"""
    return get_container().trust_center_service


async def get_access_history_service() -> AccessHistoryService:
    """FastAPI dependency for AccessHistoryService"""
    return get_container().access_history_service


async def get_login_history_service() -> LoginHistoryService:
    """FastAPI dependency for LoginHistoryService"""
    return get_container().login_history_service


async def get_notification_service() -> NotificationService:
    """FastAPI dependency for NotificationService"""
    return get_container().notification_service


async def get_monitoring_config_service() -> MonitoringConfigService:
    """FastAPI dependency for MonitoringConfigService"""
    return get_container().monitoring_config_service


async def get_monitoring_dashboard_service() -> MonitoringDashboardService:
    """FastAPI dependency for MonitoringDashboardService"""
    return get_container().monitoring_dashboard_service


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

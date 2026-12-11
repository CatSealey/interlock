import React, { createContext, useContext, useMemo } from 'react';
import { UserService } from '@/services/UserService';
import { RBACService } from '@/services/RBACService';
import { DatabaseService } from '@/services/DatabaseService';
import { AuthNetworkService } from '@/services/AuthNetworkService';
import { AutoRevokeService } from '@/services/AutoRevokeService';
import { GrantsService } from '@/services/GrantsService';
import { RLSService } from '@/services/RLSService';
import { CLSService } from '@/services/CLSService';
import { SecurityGovernanceService } from '@/services/SecurityGovernanceService';
import { SettingsService } from '@/services/SettingsService';
import { SetupService } from '@/services/SetupService';
import { SoDService } from '@/services/SoDService';
import { ProvisioningService } from '@/services/ProvisioningService';
import { RoleAssignmentService } from '@/services/RoleAssignmentService';
import { OffboardingLifecycleService } from '@/services/OffboardingLifecycleService';
import { CredentialGovernanceService } from '@/services/CredentialGovernanceService';
import { PartnerAccessService } from '@/services/PartnerAccessService';
import { ServiceAccountService } from '@/services/ServiceAccountService';
import { MonitoringService } from '@/services/MonitoringService';
import { TemplatesService } from '@/services/TemplatesService';
import { MigrationService } from '@/services/MigrationService';
import { IntegrationsService } from '@/services/IntegrationsService';
import { DataGovernanceService } from '@/services/DataGovernanceService';
import { HealthChecksService } from '@/services/HealthChecksService';
import { KnowledgeBaseService } from '@/services/KnowledgeBaseService';

interface ServiceRegistry {
  userService: UserService;
  rbacService: RBACService;
  databaseService: DatabaseService;
  authNetworkService: AuthNetworkService;
  autoRevokeService: AutoRevokeService;
  grantsService: GrantsService;
  rlsService: RLSService;
  clsService: CLSService;
  securityGovernanceService: SecurityGovernanceService;
  settingsService: SettingsService;
  setupService: SetupService;
  sodService: SoDService;
  provisioningService: ProvisioningService;
  roleAssignmentService: RoleAssignmentService;
  offboardingLifecycleService: OffboardingLifecycleService;
  credentialGovernanceService: CredentialGovernanceService;
  partnerAccessService: PartnerAccessService;
  serviceAccountService: ServiceAccountService;
  monitoringService: MonitoringService;
  templatesService: TemplatesService;
  migrationService: MigrationService;
  integrationsService: IntegrationsService;
  dataGovernanceService: DataGovernanceService;
  healthChecksService: HealthChecksService;
  knowledgeBaseService: KnowledgeBaseService;
}

const ServiceContext = createContext<ServiceRegistry | null>(null);

export const ServiceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const services = useMemo(() => ({
    userService: new UserService(),
    rbacService: new RBACService(),
    databaseService: new DatabaseService(),
    authNetworkService: new AuthNetworkService(),
    autoRevokeService: new AutoRevokeService(),
    grantsService: new GrantsService(),
    rlsService: new RLSService(),
    clsService: new CLSService(),
    securityGovernanceService: new SecurityGovernanceService(),
    settingsService: new SettingsService(),
    setupService: new SetupService(),
    sodService: new SoDService(),
    provisioningService: new ProvisioningService(),
    roleAssignmentService: new RoleAssignmentService(),
    offboardingLifecycleService: new OffboardingLifecycleService(),
    credentialGovernanceService: new CredentialGovernanceService(),
    partnerAccessService: new PartnerAccessService(),
    serviceAccountService: new ServiceAccountService(),
    monitoringService: new MonitoringService(),
    templatesService: new TemplatesService(),
    migrationService: new MigrationService(),
    integrationsService: new IntegrationsService(),
    dataGovernanceService: new DataGovernanceService(),
    healthChecksService: new HealthChecksService(),
    knowledgeBaseService: new KnowledgeBaseService(),
  }), []);

  return (
    <ServiceContext.Provider value={services}>
      {children}
    </ServiceContext.Provider>
  );
};

export const useServices = () => {
  const context = useContext(ServiceContext);
  if (!context) {
    throw new Error('useServices must be used within a ServiceProvider');
  }
  return context;
};

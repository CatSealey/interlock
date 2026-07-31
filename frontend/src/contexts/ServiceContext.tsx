import React, { createContext, useContext, useMemo } from 'react';
import { UserService } from '@/services/UserService';
import { RBACService } from '@/services/RBACService';
import { DatabaseService } from '@/services/DatabaseService';
import { AuthNetworkService } from '@/services/AuthNetworkService';
import { AutoRevokeService } from '@/services/AutoRevokeService';
import { GrantsService } from '@/services/GrantsService';
import { RLSService } from '@/services/RLSService';
import { SettingsService } from '@/services/SettingsService';
import { SetupService } from '@/services/SetupService';
import { SoDService } from '@/services/SoDService';

interface ServiceRegistry {
  userService: UserService;
  rbacService: RBACService;
  databaseService: DatabaseService;
  authNetworkService: AuthNetworkService;
  autoRevokeService: AutoRevokeService;
  grantsService: GrantsService;
  rlsService: RLSService;
  settingsService: SettingsService;
  setupService: SetupService;
  sodService: SoDService;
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
  settingsService: new SettingsService(),
  setupService: new SetupService(),
  sodService: new SoDService(),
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

export const authNetworkQueryKeys = {
  all: ['auth-network'] as const,
  networkPolicies: () => [...authNetworkQueryKeys.all, 'network-policies'] as const,
  authPolicies: () => [...authNetworkQueryKeys.all, 'auth-policies'] as const,
  identities: () => [...authNetworkQueryKeys.all, 'identities'] as const,
  networkTopology: () => [...authNetworkQueryKeys.all, 'network-topology'] as const,
  auditEvents: (hours: number) => [...authNetworkQueryKeys.all, 'audit-events', hours] as const,
  servicePrincipals: () => [...authNetworkQueryKeys.all, 'service-principals'] as const,
  sessions: () => [...authNetworkQueryKeys.all, 'sessions'] as const,
  compliancePosture: () => [...authNetworkQueryKeys.all, 'compliance-posture'] as const,
}

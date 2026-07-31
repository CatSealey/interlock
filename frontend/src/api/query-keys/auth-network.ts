export const authNetworkQueryKeys = {
  all: ['auth-network'] as const,
  networkPolicies: () => [...authNetworkQueryKeys.all, 'network-policies'] as const,
  authPolicies: () => [...authNetworkQueryKeys.all, 'auth-policies'] as const,
}

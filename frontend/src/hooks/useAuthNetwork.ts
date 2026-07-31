import { useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { authNetworkQueryKeys } from '@/api/query-keys'

export function useNetworkPolicies() {
  const { authNetworkService } = useServices()
  return useQuery({
  queryKey: authNetworkQueryKeys.networkPolicies(),
  queryFn: () => authNetworkService.getNetworkPolicies(),
  staleTime: 60000,
  })
}

export function useAuthPolicies() {
  const { authNetworkService } = useServices()
  return useQuery({
  queryKey: authNetworkQueryKeys.authPolicies(),
  queryFn: () => authNetworkService.getAuthPolicies(),
  staleTime: 60000,
  })
}

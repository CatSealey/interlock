import { useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { rlsQueryKeys } from '@/api/query-keys'

export function useRLSPolicies() {
  const { rlsService } = useServices()
  return useQuery({
  queryKey: rlsQueryKeys.policies(),
  queryFn: () => rlsService.getPolicies(),
  staleTime: 60000,
  })
}

export function useRLSStats() {
  const { rlsService } = useServices()
  return useQuery({
  queryKey: rlsQueryKeys.stats(),
  queryFn: () => rlsService.getStats(),
  staleTime: 60000,
  })
}

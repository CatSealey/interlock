import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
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

export function useCreateRLSPolicy() {
  const { rlsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: Parameters<typeof rlsService.createPolicy>[0]) => rlsService.createPolicy(request),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: rlsQueryKeys.policies() }),
  })
}

export function useRLSGovernance() {
  const { rlsService } = useServices()
  const queryClient = useQueryClient()
  const schemas = useQuery({ queryKey: [...rlsQueryKeys.all, 'lookup-schemas'], queryFn: () => rlsService.getLookupSchemas(), staleTime: 300000 })
  const createAssignment = useMutation({ mutationFn: rlsService.createAssignment.bind(rlsService), onSuccess: () => queryClient.invalidateQueries({ queryKey: rlsQueryKeys.all }) })
  return { schemas, createAssignment }
}

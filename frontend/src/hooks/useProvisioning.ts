import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { provisioningQueryKeys } from '@/api/query-keys'
import type { ProvisioningRequestPayload } from '@/types/user-governance'

export function useProvisioningArchetypes() {
  const { provisioningService } = useServices()
  return useQuery({
    queryKey: provisioningQueryKeys.archetypes(),
    queryFn: () => provisioningService.getArchetypes(),
    staleTime: 600000, // Templates are static configuration
  })
}

export function useProvisioningRequests() {
  const { provisioningService } = useServices()
  return useQuery({
    queryKey: provisioningQueryKeys.requests(),
    queryFn: () => provisioningService.getRequests(),
    staleTime: 30000,
  })
}

export function useIdentityCollisions(userName: string, email: string) {
  const { provisioningService } = useServices()
  return useQuery({
    queryKey: provisioningQueryKeys.collisions(userName, email),
    queryFn: () => provisioningService.checkCollisions(userName, email),
    enabled: !!userName && !!email,
    staleTime: 60000,
  })
}

/** Dry-run the DDL for a draft request. Mutation, not query: it is user-triggered. */
export function useProvisioningPlan() {
  const { provisioningService } = useServices()
  return useMutation({
    mutationFn: (payload: ProvisioningRequestPayload) => provisioningService.buildPlan(payload),
  })
}

export function useProvisionUser() {
  const { provisioningService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: ProvisioningRequestPayload) => provisioningService.provision(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: provisioningQueryKeys.all })
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
  })
}

export function useStageProvisioningRequest() {
  const { provisioningService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: ProvisioningRequestPayload) =>
      provisioningService.stageRequest(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: provisioningQueryKeys.requests() })
    },
  })
}

export function useApproveProvisioningRequest() {
  const { provisioningService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ requestId, approver }: { requestId: string; approver: string }) =>
      provisioningService.approveRequest(requestId, approver),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: provisioningQueryKeys.requests() })
    },
  })
}

export function useExecuteProvisioningRequest() {
  const { provisioningService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (requestId: string) => provisioningService.executeRequest(requestId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: provisioningQueryKeys.all })
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
  })
}

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { setupQueryKeys } from '@/api/query-keys'

export function useSetupStatus() {
  const { setupService } = useServices()
  return useQuery({
    queryKey: setupQueryKeys.status(),
    queryFn: () => setupService.getStatus(),
    // Status is checked on load and explicitly refreshed after setup actions.
    staleTime: 60000,
  })
}

export function useCreateDatabase() {
  const { setupService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => setupService.createDatabase(),
    onSuccess: async () => {
      await queryClient.refetchQueries({ queryKey: setupQueryKeys.status(), type: 'active' })
    },
  })
}

export function useCreateControlTables() {
  const { setupService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => setupService.createControlTables(),
    onSuccess: async () => {
      await queryClient.refetchQueries({ queryKey: setupQueryKeys.status(), type: 'active' })
    },
  })
}

export function useVerifyPermissions() {
  const { setupService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => setupService.verifyPermissions(),
    onSuccess: async () => {
      await queryClient.refetchQueries({ queryKey: setupQueryKeys.status(), type: 'active' })
    },
  })
}

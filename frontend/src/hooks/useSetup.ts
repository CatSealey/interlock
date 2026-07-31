import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { setupQueryKeys } from '@/api/query-keys'

export function useSetupStatus() {
  const { setupService } = useServices()
  return useQuery({
  queryKey: setupQueryKeys.status(),
  queryFn: () => setupService.getStatus(),
  // Only poll every 30s if not complete, otherwise stay static for 5 mins
  refetchInterval: (query) => {
      const data = query.state.data as any
      return data?.overall_complete ? false : 30000
  },
  staleTime: 60000,
  })
}

export function useCreateDatabase() {
  const { setupService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: () => setupService.createDatabase(),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: setupQueryKeys.status() })
  },
  })
}

export function useCreateControlTables() {
  const { setupService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: () => setupService.createControlTables(),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: setupQueryKeys.status() })
  },
  })
}

export function useVerifyPermissions() {
  const { setupService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: () => setupService.verifyPermissions(),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: setupQueryKeys.status() })
  },
  })
}

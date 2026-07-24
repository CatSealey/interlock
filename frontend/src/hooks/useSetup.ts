import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { setupAPI } from '@/lib/api'

export const setupQueryKeys = {
  all: ['setup'] as const,
  status: () => [...setupQueryKeys.all, 'status'] as const,
}

export function useSetupStatus() {
  return useQuery({
    queryKey: setupQueryKeys.status(),
    queryFn: async () => {
      const { data } = await setupAPI.getStatus()
      return data
    },
    refetchInterval: 5000,
    staleTime: 3000,
  })
}

export function useCreateDatabase() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const { data } = await setupAPI.createDatabase()
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: setupQueryKeys.status() })
    },
  })
}

export function useCreateControlTables() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const { data } = await setupAPI.createControlTables()
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: setupQueryKeys.status() })
    },
  })
}

export function useVerifyPermissions() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const { data } = await setupAPI.verifyPermissions()
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: setupQueryKeys.status() })
    },
  })
}

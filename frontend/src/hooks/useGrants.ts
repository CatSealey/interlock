import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { grantsQueryKeys } from '@/api/query-keys'
import type { GrantAction } from '@/types/grants'

// Fetch grants for a specific role
export function useRoleGrants(roleName: string | null) {
  const { grantsService } = useServices()
  return useQuery({
  queryKey: grantsQueryKeys.byRole(roleName || ''),
  queryFn: () => {
      if (!roleName) return Promise.resolve([])
      return grantsService.getRoleGrants(roleName)
  },
  enabled: !!roleName,
  staleTime: 15000,
  })
}

// Add/Revoke grant mutation
export function useModifyGrant() {
  const { grantsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (action: GrantAction) => grantsService.modifyGrant(action),
  onSuccess: (_, action) => {
      queryClient.invalidateQueries({
    queryKey: grantsQueryKeys.byRole(action.role_name),
      })
  },
  })
}

// Bulk grant operations
export function useBulkGrantOperation() {
  const { grantsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (actions: GrantAction[]) => grantsService.bulkGrantOperation(actions),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: grantsQueryKeys.all })
  },
  })
}

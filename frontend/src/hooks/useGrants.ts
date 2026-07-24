import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface Grant {
  role_name: string
  privilege: string
  granted_to: string
  grant_option: boolean
  created_at?: string
}

export interface GrantAction {
  role_name: string
  privilege: string
  action: 'ADD' | 'REVOKE'
  target_role?: string
  dry_run?: boolean
}

const grantsQueryKeys = {
  all: ['grants'] as const,
  byRole: (roleName: string) => [...grantsQueryKeys.all, 'role', roleName] as const,
}

// Fetch grants for a specific role
export function useRoleGrants(roleName: string | null) {
  return useQuery({
    queryKey: grantsQueryKeys.byRole(roleName || ''),
    queryFn: async () => {
      if (!roleName) return []
      const { data } = await axios.get<Grant[]>(
        `${API_BASE}/api/v1/rbac/roles/${roleName}/grants`
      )
      return data
    },
    enabled: !!roleName,
    staleTime: 15000,
  })
}

// Add/Revoke grant mutation
export function useModifyGrant() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (action: GrantAction) => {
      const method = action.action === 'ADD' ? 'post' : 'delete'
      const url = `${API_BASE}/api/v1/rbac/roles/${action.role_name}/grants`

      const { data } = await axios({
        method,
        url,
        data: {
          privilege: action.privilege,
          target_role: action.target_role,
          dry_run: action.dry_run,
        },
      })
      return data
    },
    onSuccess: (_, action) => {
      queryClient.invalidateQueries({
        queryKey: grantsQueryKeys.byRole(action.role_name),
      })
    },
  })
}

// Bulk grant operations
export function useBulkGrantOperation() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (actions: GrantAction[]) => {
      const { data } = await axios.post(
        `${API_BASE}/api/v1/rbac/roles/grants/bulk`,
        { actions }
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: grantsQueryKeys.all })
    },
  })
}

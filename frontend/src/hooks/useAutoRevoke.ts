import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/lib/api'
import type { AutoRevokeConfig, GuardrailRule, ExpiredGrant } from '@/types/auto-revoke'

const autoRevokeQueryKeys = {
  config: () => ['auto-revoke', 'config'] as const,
  rules: () => ['auto-revoke', 'rules'] as const,
  expired: () => ['auto-revoke', 'expired'] as const,
}

// Fetch auto-revoke configuration
export function useAutoRevokeConfig() {
  return useQuery({
    queryKey: autoRevokeQueryKeys.config(),
    queryFn: async () => {
      const { data } = await apiClient.get<AutoRevokeConfig>(
        '/api/v1/rbac/auto-revoke/config'
      )
      return data
    },
    staleTime: 300000,
  })
}

// Update auto-revoke configuration
export function useUpdateAutoRevokeConfig() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (config: Partial<AutoRevokeConfig>) => {
      const { data } = await apiClient.put<AutoRevokeConfig>(
        '/api/v1/rbac/auto-revoke/config',
        config
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.config() })
    },
  })
}

// Fetch guardrail rules
export function useGuardrailRules() {
  return useQuery({
    queryKey: autoRevokeQueryKeys.rules(),
    queryFn: async () => {
      const { data } = await apiClient.get(
        '/api/v1/rbac/guardrails'
      )
      // The API returns a GuardrailsStatusResponse object, not an array
      // Map rule_id -> id and enabled -> is_active for component compatibility
      // Also ensure action is uppercase to match component logic
      return (data.rules || []).map((r: any) => ({
        id: r.rule_id,
        name: r.name,
        description: r.description,
        rule_type: r.rule_type,
        condition: r.condition,
        action: (r.action || 'WARN').toUpperCase(),
        is_active: r.enabled,
        created_at: r.created_at
      })) as GuardrailRule[]
    },
    staleTime: 30000,
  })
}

// Create guardrail rule
export function useCreateGuardrailRule() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (rule: Partial<GuardrailRule>) => {
      // Map frontend fields back to backend GlueRuleRequest
      const payload = {
        rule_id: rule.id || `RULE_${Math.random().toString(36).substr(2, 9).toUpperCase()}`,
        name: rule.name,
        description: rule.description,
        rule_type: rule.rule_type,
        enabled: rule.is_active !== false,
        condition: rule.condition || {},
        action: (rule.action || 'WARN').toLowerCase(),
        severity: 'medium',
        tags: []
      }
      const { data } = await apiClient.post(
        '/api/v1/rbac/guardrails',
        payload
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.rules() })
    },
  })
}

// Delete guardrail rule
export function useDeleteGuardrailRule() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (ruleId: string) => {
      await apiClient.delete(`/api/v1/rbac/guardrails/${ruleId}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.rules() })
    },
  })
}

// Fetch expired grants
export function useExpiredGrants() {
  return useQuery({
    queryKey: autoRevokeQueryKeys.expired(),
    queryFn: async () => {
      const { data } = await apiClient.get(
        '/api/v1/rbac/auto-revoke/status'
      )
      // Extract expired list from status response and map to ExpectedGrant interface
      return (data.expired || []).map((e: any) => ({
        role_name: e.role,
        user_name: e.grantee,
        expiration_date: e.expired_at,
        days_until_expiration: -e.days_overdue
      })) as ExpiredGrant[]
    },
    refetchInterval: 60000, // Refresh every minute
    staleTime: 30000,
  })
}

// Trigger auto-revoke manually
export function useTriggerAutoRevoke() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (options: { dry_run?: boolean } = {}) => {
      const { data } = await apiClient.post(
        '/api/v1/rbac/auto-revoke/trigger',
        options
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.expired() })
    },
  })
}

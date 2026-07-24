import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface AutoRevokeConfig {
  enabled: boolean
  grace_period_days: number
  check_frequency_hours: number
  auto_revoke_on_expiration: boolean
  notify_before_hours: number
  require_approval: boolean
}

export interface GuardrailRule {
  id: string
  name: string
  description: string
  rule_type: 'SOD' | 'PRIVILEGE_CAP' | 'ROLE_LIMIT' | 'CUSTOM'
  condition: Record<string, unknown>
  action: 'WARN' | 'BLOCK' | 'REMEDIATE'
  is_active: boolean
  created_at?: string
}

export interface ExpiredGrant {
  role_name: string
  user_name: string
  expiration_date: string
  days_until_expiration: number
}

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
      const { data } = await axios.get<AutoRevokeConfig>(
        `${API_BASE}/api/v1/rbac/auto-revoke/config`
      )
      return data
    },
    staleTime: 60000,
  })
}

// Update auto-revoke configuration
export function useUpdateAutoRevokeConfig() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (config: Partial<AutoRevokeConfig>) => {
      const { data } = await axios.put<AutoRevokeConfig>(
        `${API_BASE}/api/v1/rbac/auto-revoke/config`,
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
      const { data } = await axios.get<GuardrailRule[]>(
        `${API_BASE}/api/v1/rbac/guardrails`
      )
      return data
    },
    staleTime: 30000,
  })
}

// Create guardrail rule
export function useCreateGuardrailRule() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (rule: Omit<GuardrailRule, 'id' | 'created_at'>) => {
      const { data } = await axios.post<GuardrailRule>(
        `${API_BASE}/api/v1/rbac/guardrails`,
        rule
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
      await axios.delete(`${API_BASE}/api/v1/rbac/guardrails/${ruleId}`)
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
      const { data } = await axios.get<ExpiredGrant[]>(
        `${API_BASE}/api/v1/rbac/grants/expired`
      )
      return data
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
      const { data } = await axios.post(
        `${API_BASE}/api/v1/rbac/auto-revoke/trigger`,
        options
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.expired() })
    },
  })
}

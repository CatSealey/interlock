import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { autoRevokeQueryKeys } from '@/api/query-keys'
import type { AutoRevokeConfig, GuardrailRule } from '@/types/auto-revoke'

// Fetch auto-revoke configuration
export function useAutoRevokeConfig() {
  const { autoRevokeService } = useServices()
  return useQuery({
    queryKey: autoRevokeQueryKeys.config(),
    queryFn: () => autoRevokeService.getConfig(),
    staleTime: 300000,
  })
}

// Update auto-revoke configuration
export function useUpdateAutoRevokeConfig() {
  const { autoRevokeService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (config: Partial<AutoRevokeConfig>) => autoRevokeService.updateConfig(config),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.config() })
    },
  })
}

// Fetch guardrail rules
export function useGuardrailRules() {
  const { autoRevokeService } = useServices()
  return useQuery({
    queryKey: autoRevokeQueryKeys.rules(),
    queryFn: () => autoRevokeService.getGuardrailRules(),
    staleTime: 30000,
  })
}

// Create guardrail rule
export function useCreateGuardrailRule() {
  const { autoRevokeService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (rule: Partial<GuardrailRule>) => autoRevokeService.createGuardrailRule(rule),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.rules() })
    },
  })
}

// Delete guardrail rule
export function useDeleteGuardrailRule() {
  const { autoRevokeService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (ruleId: string) => autoRevokeService.deleteGuardrailRule(ruleId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.rules() })
    },
  })
}

// Fetch expired grants
export function useExpiredGrants(enabled: boolean = true) {
  const { autoRevokeService } = useServices()
  return useQuery({
    queryKey: autoRevokeQueryKeys.expired(),
    queryFn: () => autoRevokeService.getExpiredGrants(),
    enabled,
    refetchInterval: enabled ? 5 * 60 * 1000 : false,
    refetchOnWindowFocus: false,
    staleTime: 5 * 60 * 1000,
  })
}

// Trigger auto-revoke manually
export function useTriggerAutoRevoke() {
  const { autoRevokeService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (options: { dry_run?: boolean } = {}) => autoRevokeService.triggerAutoRevoke(options),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: autoRevokeQueryKeys.expired() })
    },
  })
}

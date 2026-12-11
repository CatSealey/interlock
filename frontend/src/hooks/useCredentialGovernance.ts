import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { credentialQueryKeys } from '@/api/query-keys'
import type { StageKeyPayload } from '@/types/user-governance'

export function useCredentialPolicy() {
  const { credentialGovernanceService } = useServices()
  return useQuery({
    queryKey: credentialQueryKeys.policy(),
    queryFn: () => credentialGovernanceService.getPolicy(),
    staleTime: 600000,
  })
}

export function useCredentialHealth() {
  const { credentialGovernanceService } = useServices()
  return useQuery({
    queryKey: credentialQueryKeys.health(),
    queryFn: () => credentialGovernanceService.getHealth(),
    staleTime: 60000,
  })
}

export function useCredentialRoster() {
  const { credentialGovernanceService } = useServices()
  return useQuery({
    queryKey: credentialQueryKeys.roster(),
    queryFn: () => credentialGovernanceService.getRoster(),
    staleTime: 60000,
  })
}

export function usePasswordAudit() {
  const { credentialGovernanceService } = useServices()
  return useQuery({
    queryKey: credentialQueryKeys.passwordAudit(),
    queryFn: () => credentialGovernanceService.auditPasswords(),
    staleTime: 60000,
  })
}

export function useKeyRotation(userName: string) {
  const { credentialGovernanceService } = useServices()
  return useQuery({
    queryKey: credentialQueryKeys.rotation(userName),
    queryFn: () => credentialGovernanceService.getRotation(userName),
    enabled: !!userName,
  })
}

export function useStageSecondaryKey() {
  const { credentialGovernanceService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ userName, payload }: { userName: string; payload: StageKeyPayload }) =>
      credentialGovernanceService.stageSecondaryKey(userName, payload),
    onSuccess: (_data, { userName }) => {
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.rotation(userName) })
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.roster() })
    },
  })
}

export function useVerifySecondaryKey() {
  const { credentialGovernanceService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (userName: string) => credentialGovernanceService.verifySecondaryKey(userName),
    onSuccess: (_data, userName) => {
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.rotation(userName) })
    },
  })
}

export function useCompleteKeyRotation() {
  const { credentialGovernanceService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (userName: string) => credentialGovernanceService.completeRotation(userName),
    onSuccess: (_data, userName) => {
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.rotation(userName) })
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.roster() })
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.health() })
    },
  })
}

export function useEnforceRotationSchedule() {
  const { credentialGovernanceService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => credentialGovernanceService.enforceRotationSchedule(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.all })
    },
  })
}

export function useRevokeExpiredPats() {
  const { credentialGovernanceService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => credentialGovernanceService.revokeExpiredPats(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.all })
    },
  })
}

export function useForcePasswordChange() {
  const { credentialGovernanceService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (userName: string) => credentialGovernanceService.forcePasswordChange(userName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: credentialQueryKeys.all })
    },
  })
}

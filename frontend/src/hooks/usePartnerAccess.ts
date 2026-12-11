import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { partnerQueryKeys } from '@/api/query-keys'
import type { RegisterPartnerPayload } from '@/types/user-governance'

export function usePartnerRoster() {
  const { partnerAccessService } = useServices()
  return useQuery({
    queryKey: partnerQueryKeys.roster(),
    queryFn: () => partnerAccessService.getRoster(),
    staleTime: 60000,
  })
}

export function usePartnerSummary() {
  const { partnerAccessService } = useServices()
  return useQuery({
    queryKey: partnerQueryKeys.summary(),
    queryFn: () => partnerAccessService.getSummary(),
    staleTime: 60000,
  })
}

export function useOrphanedSponsorships() {
  const { partnerAccessService } = useServices()
  return useQuery({
    queryKey: partnerQueryKeys.orphanedSponsorships(),
    queryFn: () => partnerAccessService.getOrphanedSponsorships(),
    staleTime: 120000,
  })
}

export function usePartnerIsolationPlan(partnerId: string, enabled = false) {
  const { partnerAccessService } = useServices()
  return useQuery({
    queryKey: partnerQueryKeys.isolationPlan(partnerId),
    queryFn: () => partnerAccessService.getIsolationPlan(partnerId),
    enabled: enabled && !!partnerId,
  })
}

export function usePartnerMasking(partnerId: string, enabled = false) {
  const { partnerAccessService } = useServices()
  return useQuery({
    queryKey: partnerQueryKeys.masking(partnerId),
    queryFn: () => partnerAccessService.verifyMasking(partnerId),
    enabled: enabled && !!partnerId,
  })
}

/** Every partner mutation invalidates the same set, so they share one helper. */
function usePartnerMutationInvalidation() {
  const queryClient = useQueryClient()
  return () => queryClient.invalidateQueries({ queryKey: partnerQueryKeys.all })
}

export function useRegisterPartner() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: (payload: RegisterPartnerPayload) =>
      partnerAccessService.registerPartner(payload),
    onSuccess: invalidate,
  })
}

export function useApplyPartnerIsolation() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: ({ partnerId, cidrs }: { partnerId: string; cidrs: string[] }) =>
      partnerAccessService.applyIsolation(partnerId, cidrs),
    onSuccess: invalidate,
  })
}

export function useExtendPartnerAccess() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: ({ partnerId, days }: { partnerId: string; days: number }) =>
      partnerAccessService.extendAccess(partnerId, days),
    onSuccess: invalidate,
  })
}

export function useRevokePartnerAccess() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: (partnerId: string) => partnerAccessService.revokeAccess(partnerId),
    onSuccess: invalidate,
  })
}

export function useRecordPartnerAttestation() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: ({ partnerId, attestedBy }: { partnerId: string; attestedBy: string }) =>
      partnerAccessService.recordAttestation(partnerId, attestedBy),
    onSuccess: invalidate,
  })
}

export function useReassignPartnerSponsor() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: ({ partnerId, sponsorEmail }: { partnerId: string; sponsorEmail: string }) =>
      partnerAccessService.reassignSponsor(partnerId, sponsorEmail),
    onSuccess: invalidate,
  })
}

export function useAuditPartnerExpirations() {
  const { partnerAccessService } = useServices()
  const invalidate = usePartnerMutationInvalidation()
  return useMutation({
    mutationFn: () => partnerAccessService.auditExpirations(),
    onSuccess: invalidate,
  })
}

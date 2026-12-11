import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { healthChecksQueryKeys } from '@/api/query-keys'
import type { DormancyScanRequest, PrivilegeScanRequest, ScanRunDTO } from '@/types/health-checks'

export function useHealthOverview() {
  const { healthChecksService } = useServices()
  return useQuery({
    queryKey: healthChecksQueryKeys.overview(),
    queryFn: () => healthChecksService.getOverview(),
    staleTime: 30000,
  })
}

export function useHealthScans() {
  const { healthChecksService } = useServices()
  return useQuery({
    queryKey: healthChecksQueryKeys.scans(),
    queryFn: () => healthChecksService.listScans(),
    staleTime: 30000,
  })
}

export function useHealthViolations(scanId?: string, severity?: string) {
  const { healthChecksService } = useServices()
  return useQuery({
    queryKey: healthChecksQueryKeys.violations(scanId, severity),
    queryFn: () => healthChecksService.listViolations({ scanId, severity }),
    enabled: Boolean(scanId || severity),
  })
}

function useScanMutation<TVars>(fn: (vars: TVars) => Promise<ScanRunDTO>) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: fn,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: healthChecksQueryKeys.overview() })
    },
  })
}

export function useScanDormancy() {
  const { healthChecksService } = useServices()
  return useScanMutation((req: DormancyScanRequest) => healthChecksService.scanDormancy(req))
}

export function useScanPrivilege() {
  const { healthChecksService } = useServices()
  return useScanMutation((req: PrivilegeScanRequest) => healthChecksService.scanPrivilege(req))
}

export function useScanFutureGrants() {
  const { healthChecksService } = useServices()
  return useScanMutation<void>(() => healthChecksService.scanFutureGrants())
}

export function useScanNetwork() {
  const { healthChecksService } = useServices()
  return useScanMutation<void>(() => healthChecksService.scanNetwork())
}

export function useScanResource() {
  const { healthChecksService } = useServices()
  return useScanMutation<void>(() => healthChecksService.scanResource())
}

export function useAcknowledgeViolation() {
  const { healthChecksService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ violationId, notes }: { violationId: string; notes?: string }) =>
      healthChecksService.acknowledgeViolation(violationId, notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: healthChecksQueryKeys.all })
    },
  })
}

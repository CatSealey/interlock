import { useMutation, useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { migrationQueryKeys } from '@/api/query-keys'
import type { CleanupRequest, ExecutePhaseRequest, RoleMapping } from '@/types/migration'

export function useAssessment() {
  const { migrationService } = useServices()
  return useQuery({
    queryKey: migrationQueryKeys.assessment(),
    queryFn: () => migrationService.getAssessment(),
    staleTime: 60000,
    refetchOnWindowFocus: false,
  })
}

export function useImportUpload() {
  const { migrationService } = useServices()
  return useMutation({
    mutationFn: ({ file, prefix }: { file: File; prefix: string }) =>
      migrationService.importUpload(file, prefix),
  })
}

export function useImportLive() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (prefix: string) => migrationService.importLive(prefix) })
}

export function useBuildPlan() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (mappings: RoleMapping[]) => migrationService.buildPlan(mappings) })
}

export function useExecutePhase() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (req: ExecutePhaseRequest) => migrationService.executePhase(req) })
}

export function useCleanupPreview() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (mappings: RoleMapping[]) => migrationService.previewCleanup(mappings) })
}

export function useExecuteCleanup() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (req: CleanupRequest) => migrationService.executeCleanup(req) })
}

export function useSectors() {
  const { migrationService } = useServices()
  return useQuery({
    queryKey: migrationQueryKeys.sectors(),
    queryFn: () => migrationService.getSectors(),
    staleTime: 600000,
    refetchOnWindowFocus: false,
  })
}

export function useLoadSector() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (id: string) => migrationService.getSector(id) })
}

export function useValidateMigration() {
  const { migrationService } = useServices()
  return useMutation({ mutationFn: (mappings: RoleMapping[]) => migrationService.validate(mappings) })
}

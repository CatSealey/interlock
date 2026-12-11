import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { templatesQueryKeys } from '@/api/query-keys'
import { saveFile } from '@/utils/download'
import type {
  AuditFilters,
  BespokeRequestCreate,
  BestPracticeFilters,
  ChangeRequestCreate,
  CreateTemplateRequest,
  RoleRegisterFilters,
} from '@/types/templates'

export function useTemplateLibrary() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.library(),
    queryFn: () => templatesService.getLibrary(),
    staleTime: 30000,
  })
}

export function useGuide(guideId: string | null) {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.guide(guideId ?? ''),
    queryFn: () => templatesService.getGuide(guideId as string),
    enabled: !!guideId,
    staleTime: 300000,
  })
}

export function useCreateTemplate() {
  const { templatesService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: CreateTemplateRequest) => templatesService.createTemplate(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: templatesQueryKeys.library() })
      queryClient.invalidateQueries({ queryKey: [...templatesQueryKeys.all, 'audit-trail'] })
    },
  })
}

export function useDeleteTemplate() {
  const { templatesService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (templateId: string) => templatesService.deleteTemplate(templateId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: templatesQueryKeys.library() })
      queryClient.invalidateQueries({ queryKey: [...templatesQueryKeys.all, 'audit-trail'] })
    },
  })
}

/** Download mutation: fetches the file and hands it to the browser. */
export type DownloadTarget =
  | { kind: 'guide'; id: string; format: string }
  | { kind: 'template'; id: string; format: string }
  | { kind: 'sector'; id: string; format: string }
  | { kind: 'compliance'; id: string; format: string }
  | { kind: 'access-review' }
  | { kind: 'role-register'; format: string; filters: RoleRegisterFilters }
  | { kind: 'audit'; format: string; filters: AuditFilters }

export function useDownload() {
  const { templatesService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (target: DownloadTarget) => {
      switch (target.kind) {
        case 'guide':
          return templatesService.downloadGuide(target.id, target.format)
        case 'template':
          return templatesService.exportTemplate(target.id, target.format)
        case 'sector':
          return templatesService.downloadSectorGuide(target.id, target.format)
        case 'compliance':
          return templatesService.downloadComplianceChecklist(target.id, target.format)
        case 'access-review':
          return templatesService.downloadAccessReviewChecklist()
        case 'role-register':
          return templatesService.downloadRoleRegister(target.format, target.filters)
        case 'audit':
          return templatesService.downloadAuditTrail(target.format, target.filters)
      }
    },
    onSuccess: (file) => {
      saveFile(file)
      // Exports are recorded server-side in the audit trail and document list.
      queryClient.invalidateQueries({ queryKey: [...templatesQueryKeys.all, 'audit-trail'] })
      queryClient.invalidateQueries({ queryKey: templatesQueryKeys.compliance() })
    },
  })
}

export function useBestPractices(filters: BestPracticeFilters) {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.bestPractices(filters),
    queryFn: () => templatesService.getBestPractices(filters),
    staleTime: 60000,
  })
}

export function useSectors() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.sectors(),
    queryFn: () => templatesService.getSectors(),
    staleTime: 300000,
  })
}

export function useAccessReview() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.accessReview(),
    queryFn: () => templatesService.getAccessReview(),
    staleTime: 300000,
  })
}

export function useRoleRegister(filters: RoleRegisterFilters) {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.roleRegister(filters),
    queryFn: () => templatesService.getRoleRegister(filters),
    staleTime: 30000,
  })
}

export function useChangeRequests() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.changeRequests(),
    queryFn: () => templatesService.getChangeRequests(),
    staleTime: 15000,
  })
}

export function useSubmitChangeRequest() {
  const { templatesService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: ChangeRequestCreate) => templatesService.submitChangeRequest(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: templatesQueryKeys.changeRequests() })
      queryClient.invalidateQueries({ queryKey: [...templatesQueryKeys.all, 'audit-trail'] })
    },
  })
}

export function useBespokeRequests() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.bespokeRequests(),
    queryFn: () => templatesService.getBespokeRequests(),
    staleTime: 15000,
  })
}

export function useSubmitBespokeRequest() {
  const { templatesService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: BespokeRequestCreate) => templatesService.submitBespokeRequest(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: templatesQueryKeys.bespokeRequests() })
      queryClient.invalidateQueries({ queryKey: [...templatesQueryKeys.all, 'audit-trail'] })
    },
  })
}

export function useComplianceDocs() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.compliance(),
    queryFn: () => templatesService.getCompliance(),
    staleTime: 30000,
  })
}

export function useTraining() {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.training(),
    queryFn: () => templatesService.getTraining(),
    staleTime: 300000,
  })
}

export function useAuditTrail(filters: AuditFilters) {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.auditTrail(filters),
    queryFn: () => templatesService.getAuditTrail(filters),
    staleTime: 15000,
  })
}

export function useAuditSummary(period: string) {
  const { templatesService } = useServices()
  return useQuery({
    queryKey: templatesQueryKeys.auditSummary(period),
    queryFn: () => templatesService.getAuditSummary(period),
    staleTime: 15000,
  })
}

import type { AuditFilters, BestPracticeFilters, RoleRegisterFilters } from '@/types/templates'

export const templatesQueryKeys = {
  all: ['templates'] as const,
  library: () => [...templatesQueryKeys.all, 'library'] as const,
  guide: (guideId: string) => [...templatesQueryKeys.all, 'guide', guideId] as const,
  bestPractices: (filters: BestPracticeFilters) =>
    [...templatesQueryKeys.all, 'best-practices', filters] as const,
  sectors: () => [...templatesQueryKeys.all, 'sectors'] as const,
  accessReview: () => [...templatesQueryKeys.all, 'access-review'] as const,
  roleRegister: (filters: RoleRegisterFilters) =>
    [...templatesQueryKeys.all, 'role-register', filters] as const,
  changeRequests: () => [...templatesQueryKeys.all, 'change-requests'] as const,
  bespokeRequests: () => [...templatesQueryKeys.all, 'bespoke-requests'] as const,
  compliance: () => [...templatesQueryKeys.all, 'compliance'] as const,
  training: () => [...templatesQueryKeys.all, 'training'] as const,
  auditTrail: (filters: AuditFilters) => [...templatesQueryKeys.all, 'audit-trail', filters] as const,
  auditSummary: (period: string) => [...templatesQueryKeys.all, 'audit-summary', period] as const,
}

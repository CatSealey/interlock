import { BaseApiService } from './BaseApiService'
import type {
  AccessReviewResponse,
  AuditFilters,
  AuditSummaryResponse,
  AuditTrailResponse,
  BespokeRequestCreate,
  BestPracticeDoc,
  BestPracticeFilters,
  ChangeRequestCreate,
  ComplianceDocsResponse,
  CreateTemplateRequest,
  DownloadedFile,
  GuideDetail,
  LibraryResponse,
  RoleRegisterFilters,
  RoleRegisterResponse,
  SectorGuidance,
  TemplateDTO,
  TrainingResponse,
  WorkflowListResponse,
  WorkflowRecord,
} from '@/types/templates'

function filenameFrom(disposition: string | undefined, fallback: string): string {
  const match = /filename="?([^";]+)"?/.exec(disposition ?? '')
  return match ? match[1] : fallback
}

export class TemplatesService extends BaseApiService {
  protected readonly basePath = '/api/v1/templates'

  /** GET a file endpoint as a Blob, pairing it with the server-provided filename. */
  private async download(
    path: string,
    params: Record<string, string | number | undefined>,
    fallbackName: string,
  ): Promise<DownloadedFile> {
    try {
      const response = await this.get<Blob>(path, { params, responseType: 'blob' })
      return {
        blob: response.data,
        filename: filenameFrom(response.headers['content-disposition'], fallbackName),
      }
    } catch (error) {
      // Error bodies arrive as Blobs when responseType is 'blob'; decode so callers see the message.
      const data = (error as { response?: { data?: unknown } })?.response?.data
      let message: string | undefined
      if (data instanceof Blob) {
        try {
          message = JSON.parse(await data.text())?.error?.message
        } catch {
          // body was not JSON; fall through to the original error
        }
      }
      if (message) throw new Error(message)
      throw error
    }
  }

  // Library & templates
  public async getLibrary() {
    return (await this.get<LibraryResponse>('/library')).data
  }

  public async getGuide(guideId: string) {
    return (await this.get<GuideDetail>(`/guides/${encodeURIComponent(guideId)}`)).data
  }

  public downloadGuide(guideId: string, format: string) {
    return this.download(`/guides/${encodeURIComponent(guideId)}/download`, { format }, `${guideId}.${format}`)
  }

  public async createTemplate(request: CreateTemplateRequest) {
    return (await this.post<TemplateDTO>('/templates', request)).data
  }

  public async deleteTemplate(templateId: string) {
    return (await this.delete<Record<string, string>>(`/templates/${encodeURIComponent(templateId)}`)).data
  }

  public exportTemplate(templateId: string, format: string) {
    return this.download(`/templates/${encodeURIComponent(templateId)}/export`, { format }, `template.${format}`)
  }

  // Best practices
  public async getBestPractices(filters: BestPracticeFilters) {
    const response = await this.get<BestPracticeDoc[]>('/best-practices', {
      params: filters,
      paramsSerializer: { indexes: null },
    })
    return response.data
  }

  // Sector guidance
  public async getSectors() {
    return (await this.get<SectorGuidance[]>('/sectors')).data
  }

  public downloadSectorGuide(sectorId: string, format: string) {
    return this.download(`/sectors/${encodeURIComponent(sectorId)}/guide`, { format }, `${sectorId}.${format}`)
  }

  // Access review
  public async getAccessReview() {
    return (await this.get<AccessReviewResponse>('/access-review')).data
  }

  public downloadAccessReviewChecklist() {
    return this.download('/access-review/checklist/export', {}, 'access_review_checklist.csv')
  }

  // Role register
  public async getRoleRegister(filters: RoleRegisterFilters) {
    return (await this.get<RoleRegisterResponse>('/role-register', { params: filters })).data
  }

  public downloadRoleRegister(format: string, filters: RoleRegisterFilters) {
    return this.download('/role-register/export', { format, ...filters }, `role_register.${format}`)
  }

  // Change requests & bespoke approvals
  public async getChangeRequests() {
    return (await this.get<WorkflowListResponse>('/change-requests')).data
  }

  public async submitChangeRequest(request: ChangeRequestCreate) {
    return (await this.post<WorkflowRecord>('/change-requests', request)).data
  }

  public async getBespokeRequests() {
    return (await this.get<WorkflowListResponse>('/bespoke-requests')).data
  }

  public async submitBespokeRequest(request: BespokeRequestCreate) {
    return (await this.post<WorkflowRecord>('/bespoke-requests', request)).data
  }

  // Compliance docs
  public async getCompliance() {
    return (await this.get<ComplianceDocsResponse>('/compliance')).data
  }

  public downloadComplianceChecklist(frameworkId: string, format: string) {
    return this.download(
      `/compliance/${encodeURIComponent(frameworkId)}/export`,
      { format },
      `${frameworkId}.${format}`,
    )
  }

  // Training
  public async getTraining() {
    return (await this.get<TrainingResponse>('/training')).data
  }

  // Audit trail
  public async getAuditTrail(filters: AuditFilters) {
    return (await this.get<AuditTrailResponse>('/audit-trail', { params: filters })).data
  }

  public async getAuditSummary(period: string) {
    return (await this.get<AuditSummaryResponse>('/audit-trail/summary', { params: { period } })).data
  }

  public downloadAuditTrail(format: string, filters: AuditFilters) {
    return this.download('/audit-trail/export', { format, ...filters },
      `audit_trail.${format}`)
  }
}

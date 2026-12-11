import { BaseApiService } from './BaseApiService'
import type {
  AssessmentResponse,
  CleanupCandidate,
  CleanupRequest,
  CleanupResponse,
  ExecutePhaseRequest,
  ImportPreviewResponse,
  PhaseExecutionResponse,
  PlanResponse,
  RoleMapping,
  SectorDetail,
  SectorSummary,
  ValidationResponse,
} from '@/types/migration'

export class MigrationService extends BaseApiService {
  protected readonly basePath = '/api/v1/migration'

  public async getAssessment() {
    return (await this.get<AssessmentResponse>('/assessment')).data
  }

  public async importUpload(file: File, targetPrefix: string) {
    const form = new FormData()
    form.append('file', file)
    form.append('target_prefix', targetPrefix)
    // Let the browser set the multipart boundary rather than the JSON default.
    const response = await this.post<ImportPreviewResponse>('/import/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  }

  public async importLive(targetPrefix: string) {
    const response = await this.post<ImportPreviewResponse>('/import/live', undefined, {
      params: { target_prefix: targetPrefix },
    })
    return response.data
  }

  public async buildPlan(mappings: RoleMapping[]) {
    return (await this.post<PlanResponse>('/plan', { mappings })).data
  }

  public async executePhase(request: ExecutePhaseRequest) {
    return (await this.post<PhaseExecutionResponse>('/execute', request)).data
  }

  public async previewCleanup(mappings: RoleMapping[]) {
    return (await this.post<CleanupCandidate[]>('/cleanup/preview', { mappings })).data
  }

  public async executeCleanup(request: CleanupRequest) {
    return (await this.post<CleanupResponse>('/cleanup/execute', request)).data
  }

  public async getSectors() {
    return (await this.get<SectorSummary[]>('/sectors')).data
  }

  public async getSector(id: string) {
    return (await this.get<SectorDetail>(`/sectors/${encodeURIComponent(id)}`)).data
  }

  public async validate(mappings: RoleMapping[]) {
    return (await this.post<ValidationResponse>('/validation', { mappings })).data
  }
}

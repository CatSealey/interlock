import { BaseApiService } from './BaseApiService'
import type {
  HealthOverviewDTO,
  ScanRunDTO,
  ScanDefinitionDTO,
  HealthViolationDTO,
  DormancyScanRequest,
  PrivilegeScanRequest,
} from '@/types/health-checks'

export class HealthChecksService extends BaseApiService {
  protected readonly basePath = '/api/v1/health_checks'

  public async getOverview() {
    const response = await this.get<HealthOverviewDTO>('/overview')
    return response.data
  }

  public async scanDormancy(request: DormancyScanRequest) {
    const response = await this.post<ScanRunDTO>('/scans/dormancy', request)
    return response.data
  }

  public async scanPrivilege(request: PrivilegeScanRequest) {
    const response = await this.post<ScanRunDTO>('/scans/privilege', request)
    return response.data
  }

  public async scanFutureGrants() {
    const response = await this.post<ScanRunDTO>('/scans/future-grants')
    return response.data
  }

  public async scanNetwork() {
    const response = await this.post<ScanRunDTO>('/scans/network')
    return response.data
  }

  public async scanResource() {
    const response = await this.post<ScanRunDTO>('/scans/resource')
    return response.data
  }

  public async listScans() {
    const response = await this.get<ScanDefinitionDTO[]>('/scans')
    return response.data
  }

  public async listViolations(params: { scanId?: string; severity?: string }) {
    const response = await this.get<HealthViolationDTO[]>('/violations', {
      params: { scan_id: params.scanId, severity: params.severity },
    })
    return response.data
  }

  public async acknowledgeViolation(violationId: string, notes?: string) {
    const response = await this.post<{ success: boolean }>(
      `/violations/${encodeURIComponent(violationId)}/acknowledge`,
      { notes },
    )
    return response.data
  }
}

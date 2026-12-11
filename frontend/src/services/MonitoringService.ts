import { BaseApiService } from './BaseApiService'
import type {
  DriftFindingDTO,
  TaskExecutionDTO,
  AlertExecutionDTO,
  PipeStatusDTO,
  TrustFindingDTO,
  AccessEventDTO,
  LoginAnomalyDTO,
  NotificationChannelDTO,
  DeliveryAttemptDTO,
  MonitoringConfigDTO,
  DashboardSummaryDTO,
  ActionResponse,
  ModifyConditionRequest,
  TestConditionRequest,
  RemediateFindingRequest,
  CreateChannelRequest,
  ExceptionRequest,
  UpdateConfigRequest,
  TaskDagResponse,
  LineageResponse,
  ManualActivityResponse,
  PeriodicReviewResponse,
  PostureScoreResponse,
  PagedResult,
} from '@/types/monitoring'

export const DEFAULT_PAGE_SIZE = 50

export class MonitoringService extends BaseApiService {
  protected readonly basePath = '/api/v1/monitoring'

  // RBAC Drift
  public async getDriftFindings() {
    const response = await this.get<DriftFindingDTO[]>('/rbac-drift/findings')
    return response.data
  }

  public async runDriftScan() {
    const response = await this.post<DriftFindingDTO[]>('/rbac-drift/scan')
    return response.data
  }

  public async remediateFinding(findingId: string, request: RemediateFindingRequest) {
    const response = await this.post<ActionResponse>(
      `/rbac-drift/${encodeURIComponent(findingId)}/remediate`,
      request,
    )
    return response.data
  }

  public async getManualActivity(hours?: number) {
    const response = await this.get<ManualActivityResponse>('/rbac-drift/manual-activity', { params: { hours } })
    return response.data
  }

  public async getPeriodicReview(lookbackDays = 7) {
    const response = await this.get<PeriodicReviewResponse>('/rbac-drift/periodic-review', {
      params: { lookback_days: lookbackDays },
    })
    return response.data
  }

  // Task Monitoring
  public async getTasks(
    hours?: number, page = 1, pageSize = DEFAULT_PAGE_SIZE,
  ): Promise<PagedResult<TaskExecutionDTO>> {
    return this.getPaged<TaskExecutionDTO>('/tasks', page, pageSize, { params: { hours } })
  }

  public async getTaskDag(taskName: string) {
    const response = await this.get<TaskDagResponse>(`/tasks/${encodeURIComponent(taskName)}/dag`)
    return response.data
  }

  public async resumeTask(taskName: string) {
    const response = await this.post<ActionResponse>(`/tasks/${encodeURIComponent(taskName)}/resume`)
    return response.data
  }

  public async suspendTask(taskName: string) {
    const response = await this.post<ActionResponse>(`/tasks/${encodeURIComponent(taskName)}/suspend`)
    return response.data
  }

  public async executeTask(taskName: string) {
    const response = await this.post<ActionResponse>(`/tasks/${encodeURIComponent(taskName)}/execute`)
    return response.data
  }

  // Alert Monitoring
  public async getAlerts(
    hours?: number, page = 1, pageSize = DEFAULT_PAGE_SIZE,
  ): Promise<PagedResult<AlertExecutionDTO>> {
    return this.getPaged<AlertExecutionDTO>('/alerts', page, pageSize, { params: { hours } })
  }

  public async resumeAlert(alertName: string) {
    const response = await this.post<ActionResponse>(`/alerts/${encodeURIComponent(alertName)}/resume`)
    return response.data
  }

  public async suspendAlert(alertName: string) {
    const response = await this.post<ActionResponse>(`/alerts/${encodeURIComponent(alertName)}/suspend`)
    return response.data
  }

  public async modifyAlertCondition(alertName: string, request: ModifyConditionRequest) {
    const response = await this.post<ActionResponse>(
      `/alerts/${encodeURIComponent(alertName)}/modify-condition`,
      request,
    )
    return response.data
  }

  public async testAlertCondition(alertName: string, request: TestConditionRequest) {
    const response = await this.post<Record<string, unknown>>(
      `/alerts/${encodeURIComponent(alertName)}/test-condition`,
      request,
    )
    return response.data
  }

  // Data Ingestion
  public async getPipes(
    hours?: number, page = 1, pageSize = DEFAULT_PAGE_SIZE,
  ): Promise<PagedResult<PipeStatusDTO>> {
    return this.getPaged<PipeStatusDTO>('/ingestion/pipes', page, pageSize, { params: { hours } })
  }

  public async refreshPipe(pipeName: string) {
    const response = await this.post<ActionResponse>(`/ingestion/pipes/${encodeURIComponent(pipeName)}/refresh`)
    return response.data
  }

  public async pausePipe(pipeName: string) {
    const response = await this.post<ActionResponse>(`/ingestion/pipes/${encodeURIComponent(pipeName)}/pause`)
    return response.data
  }

  public async resumePipe(pipeName: string) {
    const response = await this.post<ActionResponse>(`/ingestion/pipes/${encodeURIComponent(pipeName)}/resume`)
    return response.data
  }

  // Trust Center
  public async getTrustFindings(
    page = 1, pageSize = DEFAULT_PAGE_SIZE,
  ): Promise<PagedResult<TrustFindingDTO>> {
    return this.getPaged<TrustFindingDTO>('/trust-center/findings', page, pageSize)
  }

  public async getTrustScore() {
    const response = await this.get<PostureScoreResponse>('/trust-center/score')
    return response.data
  }

  public async approveTrustException(findingId: string, request: ExceptionRequest) {
    const response = await this.post<ActionResponse>(
      `/trust-center/${encodeURIComponent(findingId)}/exception`,
      request,
    )
    return response.data
  }

  // Access History
  public async getAccessEvents(
    hours?: number, column?: string, page = 1, pageSize = DEFAULT_PAGE_SIZE,
  ): Promise<PagedResult<AccessEventDTO>> {
    return this.getPaged<AccessEventDTO>('/access-history/events', page, pageSize, {
      params: { hours, ...(column ? { column } : {}) },
    })
  }

  public async getExfiltrationFlags() {
    const response = await this.get<AccessEventDTO[]>('/access-history/exfiltration')
    return response.data
  }

  public async getLineage(queryId: string) {
    const response = await this.get<LineageResponse>(`/access-history/${encodeURIComponent(queryId)}/lineage`)
    return response.data
  }

  // Login History
  public async getLoginAnomalies(
    hours?: number, page = 1, pageSize = DEFAULT_PAGE_SIZE,
  ): Promise<PagedResult<LoginAnomalyDTO>> {
    return this.getPaged<LoginAnomalyDTO>('/login-history/anomalies', page, pageSize, { params: { hours } })
  }

  public async blockIp(ipAddress: string) {
    const response = await this.post<ActionResponse>(`/login-history/${encodeURIComponent(ipAddress)}/block`)
    return response.data
  }

  // Notifications
  public async getNotificationChannels() {
    const response = await this.get<NotificationChannelDTO[]>('/notifications/channels')
    return response.data
  }

  public async createNotificationChannel(request: CreateChannelRequest) {
    const response = await this.post<NotificationChannelDTO>('/notifications/channels', request)
    return response.data
  }

  public async testNotificationChannel(channelId: string) {
    const response = await this.post<DeliveryAttemptDTO>(
      `/notifications/channels/${encodeURIComponent(channelId)}/test`,
    )
    return response.data
  }

  public async getDeliveryLog(channelId: string) {
    const response = await this.get<DeliveryAttemptDTO[]>(
      `/notifications/channels/${encodeURIComponent(channelId)}/delivery-log`,
    )
    return response.data
  }

  // Config / Dashboard
  public async getConfig() {
    const response = await this.get<MonitoringConfigDTO>('/config')
    return response.data
  }

  public async updateConfig(request: UpdateConfigRequest) {
    const response = await this.put<MonitoringConfigDTO>('/config', request)
    return response.data
  }

  public async getDashboardSummary() {
    const response = await this.get<DashboardSummaryDTO>('/config/dashboard')
    return response.data
  }
}

export const monitoringService = new MonitoringService()

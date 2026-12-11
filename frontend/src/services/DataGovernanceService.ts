import { BaseApiService } from './BaseApiService'
import type {
  ApplyLabelRequest,
  AssetLineageDTO,
  ClassificationDTO,
  CreateClassificationRequest,
  DataAssetDTO,
  GovernanceSummaryDTO,
  LineageFlowDTO,
  QualityMetricDTO,
  RecordQualityMetricRequest,
  RegisterAssetRequest,
  TrackLineageRequest,
} from '@/types/data-governance'

export class DataGovernanceService extends BaseApiService {
  protected readonly basePath = '/api/v1/data_governance'

  public async getSummary() {
    return (await this.get<GovernanceSummaryDTO>('/summary')).data
  }

  public async getAssets() {
    return (await this.get<DataAssetDTO[]>('/assets')).data
  }

  public async registerAsset(request: RegisterAssetRequest) {
    return (await this.post<DataAssetDTO>('/assets', request)).data
  }

  public async deleteAsset(assetId: string) {
    return (await this.delete<{ success: boolean }>(`/assets/${encodeURIComponent(assetId)}`)).data
  }

  public async applyLabel(assetId: string, request: ApplyLabelRequest) {
    return (
      await this.put<DataAssetDTO>(`/assets/${encodeURIComponent(assetId)}/classification`, request)
    ).data
  }

  public async getLineage() {
    return (await this.get<LineageFlowDTO[]>('/lineage')).data
  }

  public async getAssetLineage(assetId: string) {
    return (await this.get<AssetLineageDTO>(`/assets/${encodeURIComponent(assetId)}/lineage`)).data
  }

  public async trackLineage(request: TrackLineageRequest) {
    return (await this.post<LineageFlowDTO>('/lineage', request)).data
  }

  public async deleteLineage(lineageId: string) {
    return (await this.delete<{ success: boolean }>(`/lineage/${encodeURIComponent(lineageId)}`)).data
  }

  public async getQualityMetrics() {
    return (await this.get<QualityMetricDTO[]>('/quality')).data
  }

  public async recordQualityMetric(request: RecordQualityMetricRequest) {
    return (await this.post<QualityMetricDTO>('/quality', request)).data
  }

  public async getClassifications() {
    return (await this.get<ClassificationDTO[]>('/classifications')).data
  }

  public async createClassification(request: CreateClassificationRequest) {
    return (await this.post<ClassificationDTO>('/classifications', request)).data
  }
}

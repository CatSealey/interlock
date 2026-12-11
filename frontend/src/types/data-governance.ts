export type AssetType = 'TABLE' | 'VIEW' | 'PROCEDURE' | 'FILE' | 'DATABASE' | 'SCHEMA'
export type ClassificationLevel = 'PUBLIC' | 'INTERNAL' | 'CONFIDENTIAL' | 'RESTRICTED'
export type RelationshipType = 'DEPENDS_ON' | 'DERIVED_FROM' | 'FEEDS_INTO'
export type QualityStatus = 'EXCELLENT' | 'GOOD' | 'FAIR' | 'POOR'

export const ASSET_TYPES: AssetType[] = ['TABLE', 'VIEW', 'PROCEDURE', 'FILE', 'DATABASE', 'SCHEMA']
export const CLASSIFICATION_LEVELS: ClassificationLevel[] = ['PUBLIC', 'INTERNAL', 'CONFIDENTIAL', 'RESTRICTED']
export const RELATIONSHIP_TYPES: RelationshipType[] = ['DEPENDS_ON', 'DERIVED_FROM', 'FEEDS_INTO']
export const QUALITY_STATUSES: QualityStatus[] = ['EXCELLENT', 'GOOD', 'FAIR', 'POOR']

export interface DataAssetDTO {
  asset_id: string
  asset_name: string
  asset_type: string
  classification: string
  owner: string
  description?: string | null
  tags: string[]
  created_at?: string | null
  last_modified_at?: string | null
  steward_email?: string | null
}

export interface RegisterAssetRequest {
  asset_id: string
  asset_name: string
  asset_type: AssetType
  classification: ClassificationLevel
  owner: string
  description?: string
  tags?: string[]
  steward_email?: string
}

export interface ApplyLabelRequest {
  classification: ClassificationLevel
  steward_email?: string
}

export interface LineageFlowDTO {
  lineage_id: string
  source_asset_id: string
  target_asset_id: string
  relationship_type: string
  description?: string | null
  created_at?: string | null
}

export interface TrackLineageRequest {
  lineage_id: string
  source_asset_id: string
  target_asset_id: string
  relationship_type: RelationshipType
  description?: string
}

export interface AssetLineageDTO {
  asset_id: string
  upstream: LineageFlowDTO[]
  downstream: LineageFlowDTO[]
}

export interface ClassificationDTO {
  classification_id: string
  classification_name: string
  level: string
  description?: string | null
  retention_days: number
  access_restricted: boolean
  created_at?: string | null
}

export interface CreateClassificationRequest {
  classification_id: string
  classification_name: string
  level: ClassificationLevel
  description?: string
  retention_days?: number
  access_restricted?: boolean
}

export interface QualityMetricDTO {
  metric_id: string
  asset_id: string
  metric_name: string
  status: string
  score: number
  description?: string | null
  measured_at?: string | null
  next_review_date?: string | null
}

export interface RecordQualityMetricRequest {
  metric_id: string
  asset_id: string
  metric_name: string
  status: QualityStatus
  score: number
  description?: string
}

export interface ClassificationCoverageDTO {
  level: string
  assets: number
  coverage_pct: number
}

export interface GovernanceSummaryDTO {
  total_assets: number
  sensitive_assets: number
  assets_with_steward: number
  steward_coverage_pct: number
  assets_by_type: Record<string, number>
  classification_coverage: ClassificationCoverageDTO[]
  lineage_flows: number
  quality_metric_count: number
  average_quality_score: number | null
  quality_by_status: Record<string, number>
}

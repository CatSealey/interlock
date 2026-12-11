export interface TemplateDTO {
  template_id: string
  template_name: string
  template_type: string
  category: string
  content: string
  description?: string | null
  sectors: string[]
  frameworks: string[]
  version: number
  is_active: boolean
}

export interface CreateTemplateRequest {
  template_name: string
  template_type: string
  category: string
  content?: string
  from_guide_id?: string
  description?: string
  sectors?: string[]
  frameworks?: string[]
}

export interface GuideSummary {
  id: string
  title: string
  description: string
  type: string
  sector: string
  template_type: string
  toc: string[]
}

export interface GuideDetail extends GuideSummary {
  content: string
}

export interface UnavailableItem {
  id: string
  title: string
  reason: string
}

export interface LibraryResponse {
  guides: GuideSummary[]
  templates: TemplateDTO[]
  unavailable: UnavailableItem[]
  supported_export_formats: string[]
  unsupported_export_formats: string[]
}

export interface ComplianceDocumentDTO {
  document_id: string
  template_id: string
  document_type: string
  sector?: string | null
  compliance_framework?: string | null
  generated_by?: string | null
  generated_at?: string | null
}

export interface SectorRoleTemplate {
  role: string
  purpose: string
  controls: string
}

export interface SectorGuidance {
  id: string
  name: string
  title: string
  frameworks: string[]
  summary: string
  role_templates: SectorRoleTemplate[]
  guidance: string[]
  health_check_focus: string[]
}

export interface ChecklistItem {
  category: string
  item: string
  owner: string
  target: string
}

export interface AccessReviewResponse {
  checklist: ChecklistItem[]
  progress_implemented: boolean
  progress_note: string
}

export interface RoleRegisterEntry {
  role_name: string
  role_scope: string
  access_level?: string | null
  database_name?: string | null
  schema_name?: string | null
  parent_role?: string | null
  child_roles: string[]
  business_owner?: string | null
  business_justification?: string | null
  is_bespoke: boolean
  is_enabled: boolean
  review_frequency_days: number
}

export interface RoleRegisterResponse {
  roles: RoleRegisterEntry[]
  total: number
  scopes: string[]
}

export interface RoleRegisterFilters {
  scope?: string
  search?: string
}

export interface ChangeRequestCreate {
  requester_name: string
  requester_email: string
  manager_name: string
  change_type: 'GRANT' | 'REVOKE' | 'MODIFY'
  affected_user: string
  roles_to_grant: string[]
  roles_to_revoke: string[]
  business_justification: string
  urgency: string
  request_sod_bypass: boolean
}

export interface BespokeRequestCreate {
  user_name: string
  department?: string
  privilege_detail: string
  business_justification: string
  risk_level: string
  exposure?: string
  mitigation: string
  expiration_days: number
  review_frequency: string
  business_owner: string
  compliance_officer: string
  ciso: string
  business_owner_approved: boolean
  compliance_officer_approved: boolean
  ciso_approved: boolean
}

export interface WorkflowRecord {
  request_id: string
  kind: string
  submitted_at: string
  submitted_by?: string | null
  status: string
  payload: Record<string, unknown>
  note: string
}

export interface WorkflowListResponse {
  items: WorkflowRecord[]
  total: number
  workflow_note: string
}

export interface AuditEntry {
  trail_id: string
  entity_type: string
  entity_id: string
  action: string
  timestamp: string
  user_id?: string | null
  details?: string | null
  changes?: Record<string, unknown> | null
}

export interface AuditTrailResponse {
  entries: AuditEntry[]
  total: number
  returned: number
}

export interface AuditFilters {
  user?: string
  action?: string
  entity_type?: string
  since?: string
  until?: string
  limit?: number
}

export interface AuditSummaryResponse {
  period: string
  since: string
  total: number
  by_action: Record<string, number>
  by_entity_type: Record<string, number>
}

export interface ComplianceControl {
  ref: string
  title: string
  evidence: string[]
}

export interface ComplianceFramework {
  id: string
  name: string
  controls: ComplianceControl[]
}

export interface ComplianceDocsResponse {
  frameworks: ComplianceFramework[]
  documents: ComplianceDocumentDTO[]
  assessment_implemented: boolean
  assessment_note: string
  unavailable: string[]
}

export interface TrainingTask {
  phase: string
  task: string
  material: string
  guide_id: string
  duration: string
}

export interface TrainingScenario {
  id: string
  title: string
  steps: string[]
  expected: string
}

export interface TrainingResponse {
  onboarding: TrainingTask[]
  scenarios: TrainingScenario[]
  unavailable: string[]
}

export interface BestPracticeDoc {
  id: string
  title: string
  type: string
  sector: string
  version: string
}

export interface BestPracticeFilters {
  search?: string
  doc_type?: string[]
  sector?: string[]
}

export interface DownloadedFile {
  blob: Blob
  filename: string
}

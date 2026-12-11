export interface RoleMapping {
  target_role: string
  legacy_role?: string | null
  parent_role?: string | null
}

export interface MigrationConflict {
  severity: 'ERROR' | 'WARNING' | string
  code: string
  message: string
  items: string[]
}

export interface AssessmentResponse {
  total_roles: number
  system_roles: number
  conforming_roles: number
  non_conforming_roles: string[]
  hierarchy_edges: number
  cycles: string[]
  orphan_roles: string[]
  normalization_score: number
  findings: MigrationConflict[]
  warnings: string[]
}

export interface ImportPreviewResponse {
  source: string
  total_rows: number
  mappings: RoleMapping[]
  row_errors: string[]
  conflicts: MigrationConflict[]
}

export interface PlanStatement {
  phase: number
  action: string
  sql: string
  status: string
  detail?: string | null
}

export interface PlanPhase {
  phase: number
  title: string
  risk_level: string
  statements: PlanStatement[]
  pending: number
  skipped: number
}

export interface PlanResponse {
  blocked: boolean
  total_statements: number
  conflicts: MigrationConflict[]
  phases: PlanPhase[]
}

export interface ExecutePhaseRequest {
  mappings: RoleMapping[]
  phase: number
  dry_run: boolean
  confirm: boolean
}

export interface PhaseExecutionResponse {
  phase: number
  title: string
  dry_run: boolean
  executed: boolean
  succeeded: number
  failed: number
  skipped: number
  message: string
  statements: PlanStatement[]
}

export interface CleanupCandidate {
  legacy_role: string
  target_role: string
  eligible: boolean
  reason: string
}

export interface CleanupRequest {
  mappings: RoleMapping[]
  dry_run: boolean
  confirm: boolean
}

export interface CleanupResponse {
  dry_run: boolean
  executed: boolean
  dropped: number
  failed: number
  message: string
  results: { role: string; status: string; detail: string }[]
}

export interface SectorGuardrail {
  title: string
  description: string
}

export interface SectorSummary {
  id: string
  label: string
  summary: string
  guardrails: SectorGuardrail[]
  role_count: number
  guardrails_enforced: boolean
}

export interface SectorDetail extends SectorSummary {
  mappings: RoleMapping[]
}

export interface ValidationCheck {
  check_type: string
  passed: boolean
  detail: string
  items: string[]
}

export interface ValidationResponse {
  total_checks: number
  passed: number
  failed: number
  validation_pct: number
  checks: ValidationCheck[]
}

export const TARGET_PREFIXES = ['FR_', 'AR_', 'SR_'] as const

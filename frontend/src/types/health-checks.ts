export interface HealthOverviewDTO {
  overall_score: number
  status: string
  dormancy_issues: number
  privilege_issues: number
  network_issues: number
  recommendations: string[]
  /** False when no scan definitions exist; score/status are then not meaningful. */
  has_scans: boolean
}

/**
 * Result of running a scan. While `implemented` is false the backend scanner
 * is a placeholder that does not query Snowflake: an empty `violations` list
 * means "no data", not "no problems".
 */
export interface ScanRunDTO {
  scan_id: string
  scan_type: string
  implemented: boolean
  message: string
  violations: Record<string, unknown>[]
  violation_count: number
}

export interface ScanDefinitionDTO {
  scan_id: string
  scan_type: string
  scan_name: string
  status: string
  inactive_days_threshold: number
  dormant_days_threshold: number
  accountadmin_limit: number
  is_active: boolean
  description?: string | null
  notes?: string | null
}

export interface HealthViolationDTO {
  violation_id: string
  scan_id: string
  violation_type: string
  severity: string
  details: Record<string, unknown>
  remediation?: string | null
}

export interface DormancyScanRequest {
  inactive_days_threshold: number
  dormant_days_threshold?: number
}

export interface PrivilegeScanRequest {
  accountadmin_limit: number
}

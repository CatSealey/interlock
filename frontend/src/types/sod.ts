export interface SoDConstraint {
  constraint_name: string
  constraint_type: string
  role_or_function_a: string
  role_or_function_b: string
  description?: string
  severity: string
  is_enabled: boolean
  enforced_on?: string
}

export interface SoDViolation {
  violation_id: string
  constraint_name: string
  user_or_role: string
  violation_type: string
  role_a: string
  role_b: string
  severity: string
  is_resolved: boolean
  resolution_notes?: string
}

/** Result of POST /sod/violations/scan. */
export interface SoDScanResult {
  constraints_scanned: number
  users_evaluated: number
  new_violation_count: number
  already_open_count: number
  hierarchy_available: boolean
  warnings: string[]
  new_violations: SoDViolation[]
}

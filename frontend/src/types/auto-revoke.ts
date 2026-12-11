export interface AutoRevokeConfig {
  enabled: boolean
  grace_period_days: number
  check_frequency_hours: number
  auto_revoke_on_expiration: boolean
  notify_before_hours: number
  require_approval: boolean
  max_revocations_per_run: number
}

export interface GuardrailRule {
  id: string
  name: string
  description: string
  rule_type: 'SOD' | 'PRIVILEGE_CAP' | 'ROLE_LIMIT' | 'CUSTOM'
  condition: Record<string, unknown>
  action: 'WARN' | 'BLOCK' | 'REMEDIATE'
  is_active: boolean
  created_at?: string
}

export interface ExpiredGrant {
  role_name: string
  user_name: string
  expiration_date: string
  days_until_expiration: number
}

/** Response of POST /rbac/auto-revoke/trigger. */
export interface AutoRevokeExecution {
  success: boolean
  revoked_count: number
  failed_count: number
  total_expired: number
  errors?: string[] | null
  message: string
  dry_run: boolean
  /** Present on dry runs: the bindings a real run would revoke. */
  planned_revocations?: Array<{
    role_name: string
    grantee_name: string
    grantee_type: string
    binding_id: string
  }> | null
}

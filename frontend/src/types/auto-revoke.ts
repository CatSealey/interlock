export interface AutoRevokeConfig {
    enabled: boolean
    grace_period_days: number
    check_frequency_hours: number
    auto_revoke_on_expiration: boolean
    notify_before_hours: number
    require_approval: boolean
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

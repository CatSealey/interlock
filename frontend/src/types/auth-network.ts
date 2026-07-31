export interface NetworkPolicy {
    policy_id: string
    policy_name: string
    policy_type: string
    description?: string
    is_enabled: boolean
    ip_whitelist_entries: string[]
    vpc_rules: string[]
}

export interface AuthPolicy {
    policy_id: string
    policy_name: string
    description?: string
    requires_mfa: boolean
    requires_sso: boolean
    ip_restricted: boolean
    allowed_auth_methods: string[]
    is_enabled: boolean
}

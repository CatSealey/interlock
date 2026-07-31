export interface CreateUserRequest {
    user_name: string
    user_type: string
    email: string
    login_name?: string
    display_name?: string
    first_name?: string
    last_name?: string
    description?: string
    must_change_password?: boolean
    default_warehouse?: string
    default_namespace?: string
    default_role?: string
    default_secondary_roles?: string
    mins_to_bypass_mfa?: number
}

export interface UserResponse {
    user_name: string
    user_type: string
    email: string
    login_name?: string
    display_name?: string
    first_name?: string
    last_name?: string
    description?: string
    is_enabled: boolean
    last_login?: string
    must_change_password: boolean
    compliance_profile?: string
    default_warehouse?: string
    default_namespace?: string
    default_role?: string
    default_secondary_roles?: string
    has_password: boolean
    has_rsa_public_key: boolean
    snowflake_lock: boolean
    ext_authn_duo: boolean
    ext_authn_uid?: string
    mins_to_bypass_mfa?: number
    owner?: string
    expires_at_time?: string
    locked_until_time?: string
    has_mfa: boolean
    has_pat: boolean
    has_workload_identity: boolean
    is_from_organization_user: boolean
}

export interface PartnerAccessResponse {
    partner_id: string
    partner_name: string
    user_name: string
    partner_type: string
    connection_status: string
    expiration_date?: string
    is_active: boolean
}

export interface UserCredentialResponse {
    credential_id: string
    user_name: string
    credential_type: string
    fingerprint?: string
    created_at?: string
    last_used_at?: string
    expires_at?: string
    status: string
}

export interface SCIMHealthResponse {
    status: string
    last_sync: string
    users_syncing: number
    group_mappings: number
    errors: string[]
}

export interface SCIMActivityResponse {
    id: string
    event_type: string
    user_name: string
    status: string
    timestamp: string
    details?: string
    source: string
}

export interface SCIMStatusResponse {
    is_enabled: boolean
}

export interface SCIMSummaryResponse {
    status: SCIMStatusResponse
    health?: SCIMHealthResponse
    recent_activity: SCIMActivityResponse[]
}

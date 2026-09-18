export interface UserBasicInfo {
  user_name: string
  user_type: string
  email: string
  login_name?: string
  display_name?: string
  first_name?: string
  last_name?: string
  description?: string
}

export interface UserStatus {
  is_enabled: boolean
  last_login?: string
  must_change_password: boolean
  owner?: string
  expires_at_time?: string
  locked_until_time?: string
}

export interface UserSnowflakeConfig {
  compliance_profile?: string
  default_warehouse?: string
  default_namespace?: string
  default_role?: string
  default_secondary_roles?: string
}

export interface UserSecurityInfo {
  has_password: boolean
  has_rsa_public_key: boolean
  snowflake_lock: boolean
  ext_authn_duo: boolean
  ext_authn_uid?: string
  mins_to_bypass_mfa?: number
  has_mfa: boolean
  has_pat: boolean
  has_workload_identity: boolean
  is_from_organization_user: boolean
  is_scim_managed?: boolean
}

export interface CreateUserRequest extends UserBasicInfo, UserSnowflakeConfig {
  must_change_password?: boolean
  mins_to_bypass_mfa?: number
}

export interface UserResponse extends UserBasicInfo, UserStatus, UserSnowflakeConfig, UserSecurityInfo { }

export interface User extends UserResponse { }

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

export type SCIMSummary = SCIMSummaryResponse

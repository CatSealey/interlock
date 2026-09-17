export interface NetworkPolicy {
  policy_id: string
  policy_name: string
  policy_type: string
  description?: string
  is_enabled: boolean
  ip_whitelist_entries: string[]
  vpc_rules: string[]
  created_by?: string
  scope: string
  bound_entities: string[]
  blocked_ip_list: string[]
  expiration_date: string | null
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
  created_by?: string
  enforcement_mode: string
  client_types_allowed: string[]
  attached_user_count: number
}

export interface CreateNetworkPolicyRequest {
  policy_id: string
  policy_name: string
  policy_type?: string
  description?: string
  ip_whitelist_entries?: string[]
  vpc_rules?: string[]
  created_by?: string
  scope?: string
  bound_entities?: string[]
  blocked_ip_list?: string[]
  expiration_date?: string | null
}

export interface CreateAuthPolicyRequest {
  policy_id: string
  policy_name: string
  description?: string
  requires_mfa?: boolean
  requires_sso?: boolean
  ip_restricted?: boolean
  allowed_auth_methods?: string[]
  created_by?: string
  enforcement_mode?: string
  client_types_allowed?: string[]
  attached_user_count?: number
}

export interface Identity {
  user_name: string
  user_type: string
  auth_method: string
  sso_enforced: boolean
  mfa_enrolled: boolean
  has_admin_privileges: boolean
  drift_flag: string | null
}

export interface NetworkSubnet {
  subnet_cidr: string
  policy_associations: string[]
  last_active_timestamp: string | null
  connection_count_30d: number
  risk_score: string
  risk_reason: string | null
}

export interface AuditEvent {
  audit_event_id: string
  timestamp: string
  category: string
  event_name: string
  actor: string
  client_ip: string | null
  session_id: string | null
  severity: string
  details: Record<string, unknown>
}

export interface ServicePrincipal {
  service_account_id: string
  owner_email: string | null
  auth_type: string
  key_age_days: number
  rotation_status: string
  has_secondary_key: boolean
}

export interface Session {
  session_id: string
  user_name: string
  initial_ip: string | null
  current_ip: string | null
  session_age_hours: number
  anomaly_flag: string | null
}

export interface DriftEvent {
  event_id: string
  timestamp: string
  event_type: string
  severity: string
  affected_object: string
  compliance_framework_impact: string[]
  remediation_ddl: string | null
}

export interface EvidencePack {
  evidence_pack_id: string
  framework: string
  generated_at: string
  generated_by: string | null
  included_controls: string[]
  artifact_uri: string | null
}

export interface RemediateIdentityRequest {
  action: string
}

export interface PurgeStaleIPRequest {
  is_nat_exception?: boolean
  is_owner_tagged?: boolean
}

export interface ExportAuditRequest {
  destination: string
  hours?: number
}

export interface ExportAuditResponse {
  success: boolean
  exported_count: number
}

export interface RegisterServicePrincipalRequest {
  service_account_id: string
  owner_email: string
  auth_type?: string
}

export interface RotateKeyPairRequest {
  public_key_pem: string
}

export interface GenerateEvidencePackRequest {
  framework: string
  generated_by?: string
}

export interface ActionResponse {
  success: boolean
}

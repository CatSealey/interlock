export interface RoleHierarchyNode {
  role_name: string
  role_scope: string
  parent_role?: string | null
  is_app_managed: boolean
  children: RoleHierarchyNode[]
}

export interface RoleHierarchyResponse {
  roles: RoleHierarchyNode[]
  total_count: number
}

export interface DriftItem {
  id: string
  role_name: string
  type: 'missing_role' | 'extra_role' | 'permission_mismatch' | 'user_mismatch'
  severity: 'low' | 'medium' | 'high' | 'critical'
  description: string
  current_state: string
  expected_state: string
  actual_state: string
  remediation_action: string
  details?: Record<string, unknown>
}

export interface ReconciliationDriftResponse {
  drift_count: number
  drift_items: DriftItem[]
  last_reconciliation?: string | null
  health_score: number
}

export interface RemediateDriftRequest {
  items: {
  id: string
  type: string
  action: string
  }[]
}

export interface RemediateDriftResponse {
  success: boolean
  message: string
}

export interface CreateRoleRequest {
  role_name: string
  role_scope: string
  access_level?: string | null
  database_name?: string | null
  schema_name?: string | null
  parent_role_name?: string | null
  is_bespoke?: boolean
  business_owner?: string | null
}

export interface RoleDefinition {
  role_id: string
  role_name: string
  role_type: string
  role_scope: string
  parent_role?: string | null
  business_owner?: string | null
  is_enabled: boolean
}

export interface Role extends RoleDefinition { }

export interface CreateRoleResponse {
  success: boolean
  role?: RoleDefinition | null
  errors?: string[] | null
}

export interface GrantRoleRequest {
  role_name: string
  grantee_type: string
  grantee_name: string
  binding_reason?: string | null
  is_exception?: boolean
  approved_by?: string | null
}

export interface RoleBinding {
  binding_id: string
  role_id: string
  user_name: string
  binding_reason?: string | null
  binding_date: string
  expiration_date?: string | null
  is_active: boolean
}

export interface GrantRoleResponse {
  success: boolean
  binding?: RoleBinding | null
  errors?: string[] | null
}

export interface RoleReference {
  role_name: string
}

export interface OffboardUserRequest {
  user_name: string
  grace_period_days?: number
  reason?: string
  immediate_revoke?: boolean
  clean_ownership?: boolean
}

export interface OffboardUserResponse {
  success: boolean
  user_name?: string | null
  revoked_count: number
  scheduled_count: number
  revocation_date?: string | null
  grace_period_days: number
  errors?: string[] | null
}

export interface DeployTemplateRequest {
  template_type: string
}

export interface DeployTemplateResponse {
  success: boolean
  template_name?: string | null
  roles_created: number
  grants_applied: number
  role_names?: string[] | null
  actions_taken?: string[] | null
  errors?: string[] | null
}

export interface TemplateInfo {
  name: string
  description: string
  documentation: string
  role_count: number
  grant_count: number
  use_cases: string[]
}

export interface TemplatesResponse {
  templates: Record<string, TemplateInfo>
  total_count: number
}

export interface Database {
  database_name: string
  is_managed: boolean
  role_count?: number
}

export interface DatabaseRole {
  id: string
  role_name: string
  database_name: string
  access_level: string
  is_active: boolean
  created_at?: string
}

export interface RoleCount {
  present: number
  total: number
  status: string
}

export interface GrantCount {
  count: number
  status: string
}

export interface DatabaseRoleStatus {
  database_name: string
  status: string
  db_roles: RoleCount
  db_grants: RoleCount
  db_permissions: RoleCount
  schema_roles: RoleCount
  schema_grants: RoleCount
  schema_permissions: RoleCount
  non_standard_roles_count: number
}

export interface PermissionCounts {
  db_roles_with_perms: number
  schema_roles_with_perms: number
  db_total: number
  schema_total: number
}

export interface StandardizedRole {
  role_id: string
  layer: string
  role_level: string
  description?: string
  is_active: boolean
  created_at?: string
  updated_at?: string
}

export interface StandardizedGrant {
  grant_id: string
  layer: string
  child_level: string
  parent_level: string
  description?: string
  is_active: boolean
  created_at?: string
  updated_at?: string
}

export interface AccountRoleMapping {
  mapping_id: string
  role_id: string
  account_role_name: string
  is_active: boolean
}

export interface RolePermission {
  role_permission_id: string
  privilege: string
  child_object_type?: string
  privilege_type?: string
  is_active: boolean
}

export interface DeploymentPlan {
  database_name: string
  statements: string[]
  total_statements: number
}

export interface DeployResponse {
  success: boolean
  database_name: string
  statements_executed: number
  failed_statements: number
  message: string
  errors?: string[] | null
}

export interface AuditLogEntry {
  audit_id: string
  object_type: string
  object_id: string
  action: string
  changed_by: string
  changed_at?: string
  reason?: string
}

export interface AuditTrail {
  entries: AuditLogEntry[]
  total_count: number
}

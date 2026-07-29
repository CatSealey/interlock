import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface Database {
  name: string
  managed: boolean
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
  db_grants: GrantCount
  db_permissions: GrantCount
  schema_roles: RoleCount
  schema_grants: GrantCount
  schema_permissions: GrantCount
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

// Query keys factory
const databaseQueryKeys = {
  all: ['databases'] as const,
  lists: () => [...databaseQueryKeys.all, 'list'] as const,
  detail: (id: string) => [...databaseQueryKeys.all, 'detail', id] as const,
  roles: () => [...databaseQueryKeys.all, 'roles'] as const,
  status: (dbName: string) => [...databaseQueryKeys.all, 'status', dbName] as const,
  permissionCounts: () => [...databaseQueryKeys.all, 'permission-counts'] as const,
  standardizedRoles: () => [...databaseQueryKeys.all, 'standardized-roles'] as const,
  standardizedGrants: () => [...databaseQueryKeys.all, 'standardized-grants'] as const,
  rolePermissions: (roleId: string) => [...databaseQueryKeys.all, 'role-permissions', roleId] as const,
  deploymentPlan: (dbName: string) => [...databaseQueryKeys.all, 'deployment-plan', dbName] as const,
  auditTrail: () => [...databaseQueryKeys.all, 'audit-trail'] as const,
}

// Fetch all managed databases
export function useManagedDatabases() {
  return useQuery({
    queryKey: databaseQueryKeys.lists(),
    queryFn: async () => {
      const { data } = await axios.get<{ databases: Array<{ database_name: string, is_managed: boolean }>, total_count: number }>(`${API_BASE}/api/v1/rbac/databases`)

      // Filter out duplicate database names to ensure a clean UI
      const uniqueDatabases = (data.databases || []).reduce((acc: any[], db) => {
        if (!acc.find(item => item.database_name === db.database_name)) {
          acc.push(db)
        }
        return acc
      }, [])

      return uniqueDatabases.map(db => ({
        name: db.database_name,
        managed: db.is_managed,
      }))
    },
    staleTime: 30000,
  })
}

// Fetch database roles
export function useDatabaseRoles() {
  return useQuery({
    queryKey: databaseQueryKeys.roles(),
    queryFn: async () => {
      const { data } = await axios.get<{ roles: DatabaseRole[], total_count: number }>(`${API_BASE}/api/v1/rbac/database-roles`)
      return data.roles || []
    },
    staleTime: 30000,
  })
}

// Create database role mutation
export function useCreateDatabaseRole() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (role: Omit<DatabaseRole, 'id' | 'created_at'>) => {
      const { data } = await axios.post<DatabaseRole>(
        `${API_BASE}/api/v1/rbac/database-roles`,
        role
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.roles() })
    },
  })
}

// Update database role mutation
export function useUpdateDatabaseRole() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (role: DatabaseRole) => {
      const { data } = await axios.put<DatabaseRole>(
        `${API_BASE}/api/v1/rbac/database-roles/${role.id}`,
        role
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.roles() })
    },
  })
}

// Delete database role mutation
export function useDeleteDatabaseRole() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (roleId: string) => {
      await axios.delete(`${API_BASE}/api/v1/rbac/database-roles/${roleId}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.roles() })
    },
  })
}

// Get database role status
export function useGetDatabaseRoleStatus(databaseName: string | null) {
  return useQuery({
    queryKey: databaseName ? databaseQueryKeys.status(databaseName) : ['disabled'],
    queryFn: async () => {
      if (!databaseName) return null
      const { data } = await axios.get<DatabaseRoleStatus>(
        `${API_BASE}/api/v1/rbac/database-roles/status/${databaseName}`
      )
      return data
    },
    staleTime: 300000,           // 5 minutes (governance status doesn't change rapidly)
    gcTime: 600000,              // 10 minutes
    enabled: !!databaseName,
    refetchOnWindowFocus: false, // Don't refetch on tab switch
  })
}

// Get permission counts
export function usePermissionCounts() {
  return useQuery({
    queryKey: databaseQueryKeys.permissionCounts(),
    queryFn: async () => {
      const { data } = await axios.get<PermissionCounts>(
        `${API_BASE}/api/v1/rbac/database-roles/permission-counts`
      )
      return data
    },
    staleTime: 60000,
  })
}

// Deploy database roles
export function useDeployDatabaseRoles(databaseName: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const { data } = await axios.post(
        `${API_BASE}/api/v1/rbac/database-roles/${databaseName}/deploy`
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(databaseName) })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.lists() })
    },
  })
}

// Standardize database roles
export function useStandardizeDatabaseRoles(databaseName: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const { data } = await axios.post(
        `${API_BASE}/api/v1/rbac/database-roles/${databaseName}/standardize`
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(databaseName) })
    },
  })
}

// Offboard database roles
export function useOffboardDatabaseRoles(databaseName: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const { data } = await axios.post(
        `${API_BASE}/api/v1/rbac/database-roles/${databaseName}/offboard`
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.lists() })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(databaseName) })
    },
  })
}

// Fetch standardized roles catalog
export function useStandardizedRolesCatalog() {
  return useQuery({
    queryKey: databaseQueryKeys.standardizedRoles(),
    queryFn: async () => {
      const { data } = await axios.get<{ roles: StandardizedRole[], total_count: number }>(
        `${API_BASE}/api/v1/rbac/database-roles/standardized/catalog`
      )
      return data.roles || []
    },
    staleTime: 30000,
  })
}

// Fetch standardized grants
export function useStandardizedGrantsCatalog() {
  return useQuery({
    queryKey: databaseQueryKeys.standardizedGrants(),
    queryFn: async () => {
      const { data } = await axios.get<{ grants: StandardizedGrant[], total_count: number }>(
        `${API_BASE}/api/v1/rbac/database-roles/standardized/grants`
      )
      return data.grants || []
    },
    staleTime: 30000,
  })
}

// Fetch role permissions
export function useRolePermissions(roleId: string) {
  return useQuery({
    queryKey: databaseQueryKeys.rolePermissions(roleId),
    queryFn: async () => {
      const { data } = await axios.get<RolePermission[]>(
        `${API_BASE}/api/v1/rbac/database-roles/${roleId}/permissions`
      )
      return data || []
    },
    staleTime: 30000,
    enabled: !!roleId,
  })
}

// Save standardized role
export function useSaveStandardizedRole() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (role: {
      role_id: string
      layer: string
      role_level: string
      description?: string
      reason?: string
    }) => {
      const { data } = await axios.post(
        `${API_BASE}/api/v1/rbac/database-roles/standardized/role`,
        role
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.standardizedRoles() })
    },
  })
}

// Toggle standardized role active status
export function useToggleStandardizedRoleActive() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async ({
      roleId,
      isActive,
      reason,
    }: {
      roleId: string
      isActive: boolean
      reason?: string
    }) => {
      const { data } = await axios.put(
        `${API_BASE}/api/v1/rbac/database-roles/standardized/role/${roleId}/toggle`,
        null,
        {
          params: { is_active: isActive, reason: reason || null },
        }
      )
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.standardizedRoles() })
    },
  })
}

// Fetch deployment plan
export function useDeploymentPlan(databaseName: string) {
  return useQuery({
    queryKey: databaseQueryKeys.deploymentPlan(databaseName),
    queryFn: async () => {
      const { data } = await axios.get<DeploymentPlan>(
        `${API_BASE}/api/v1/rbac/database-roles/standardized/deployment-plan/${databaseName}`
      )
      return data
    },
    staleTime: 30000,
    enabled: !!databaseName,
  })
}

// Fetch audit trail
export function useAuditTrail(limit: number = 50) {
  return useQuery({
    queryKey: databaseQueryKeys.auditTrail(),
    queryFn: async () => {
      const { data } = await axios.get<AuditTrail>(
        `${API_BASE}/api/v1/rbac/database-roles/standardized/audit-trail`,
        {
          params: { limit },
        }
      )
      return data
    },
    staleTime: 60000,
  })
}

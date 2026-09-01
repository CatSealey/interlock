import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { databaseQueryKeys } from '@/api/query-keys'
import type {
  DatabaseRole,
} from '@/types/database'

// Fetch all databases
export function useManagedDatabases() {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.lists(),
    queryFn: async () => {
      const data = await databaseService.getManagedDatabases();
      return data.databases || [];
    },
    staleTime: 60000,
  })
}

// Fetch all databases (alias for legacy/other components)
export const useDatabases = useManagedDatabases;

export function useUnmanagedDatabases() {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.unmanaged(),
    queryFn: async () => (await databaseService.getUnmanagedDatabases()).databases || [],
    staleTime: 60000,
  })
}

export function useManageDatabase() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ databaseName, isManaged }: { databaseName: string, isManaged: boolean }) =>
      databaseService.manageDatabase(databaseName, isManaged),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.lists() })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.unmanaged() })
    },
  })
}

// Fetch database roles
export function useDatabaseRoles() {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.roles(),
    queryFn: async () => {
      const data = await databaseService.getDatabaseRoles();
      return data.roles || [];
    },
    staleTime: 60000,
  })
}

// Create database role mutation
export function useCreateDatabaseRole() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (role: Omit<DatabaseRole, 'id' | 'created_at'>) => databaseService.createDatabaseRole(role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.roles() })
    },
  })
}

// Update database role mutation
export function useUpdateDatabaseRole() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (role: DatabaseRole) => databaseService.updateDatabaseRole(role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.roles() })
    },
  })
}

// Delete database role mutation
export function useDeleteDatabaseRole() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (roleId: string) => databaseService.deleteDatabaseRole(roleId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.roles() })
    },
  })
}

// Get database role status
export function useGetDatabaseRoleStatus(databaseName: string | null) {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.status(databaseName || ''),
    queryFn: () => {
      if (!databaseName) return Promise.resolve(null)
      return databaseService.getDatabaseRoleStatus(databaseName)
    },
    enabled: !!databaseName,
    staleTime: 60000,
  })
}

// Get status for many databases in a single request, e.g. for the Discovery table.
// Avoids issuing one HTTP call (and the Snowflake round trips behind it) per row.
export function useGetDatabaseRoleStatusBulk(databaseNames: string[]) {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.statusBulk(databaseNames),
    queryFn: () => databaseService.getDatabaseRoleStatusBulk(databaseNames),
    enabled: databaseNames.length > 0,
    staleTime: 60000,
  })
}

// Deploy roles to database
export function useDeployDatabaseRoles(databaseName: string) {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => databaseService.deployDatabaseRoles(databaseName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(databaseName) })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.statusBulkAll() })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.lists() })
      // The plan is a diff against Snowflake, so it is stale the moment the
      // statements run. Without this the modal keeps offering commands that
      // have already been applied.
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.deploymentPlan(databaseName) })
    },
  })
}

// Standardize database roles
export function useStandardizeDatabaseRoles(databaseName: string) {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => databaseService.standardizeDatabaseRoles(databaseName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(databaseName) })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.statusBulkAll() })
    },
  })
}

// Offboard database
export function useOffboardDatabaseRoles(databaseName: string) {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => databaseService.offboardDatabaseRoles(databaseName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(databaseName) })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.statusBulkAll() })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.lists() })
    },
  })
}

// Fetch standardized roles catalog
export function useStandardizedRolesCatalog() {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.standardizedRoles(),
    queryFn: async () => {
      const data = await databaseService.getStandardizedRolesCatalog();
      return data.roles || []
    },
    staleTime: 60000,
  })
}

// Fetch standardized grants catalog
export function useStandardizedGrantsCatalog() {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.standardizedGrants(),
    queryFn: async () => {
      const data = await databaseService.getStandardizedGrantsCatalog();
      return data.grants || []
    },
    staleTime: 60000,
  })
}

// Save standardized role
export function useSaveStandardizedRole() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (role: any) => databaseService.saveStandardizedRole(role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.standardizedRoles() })
    },
  })
}

// Toggle standardized role active status
export function useToggleStandardizedRoleActive() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ roleId, isActive, reason }: { roleId: string, isActive: boolean, reason?: string }) =>
      databaseService.toggleStandardizedRoleActive(roleId, isActive, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.standardizedRoles() })
    },
  })
}

// Delete a standardized role
export function useDeleteStandardizedRole() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ roleId, reason }: { roleId: string, reason?: string }) =>
      databaseService.deleteStandardizedRole(roleId, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.standardizedRoles() })
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.standardizedGrants() })
    },
  })
}

// Fetch deployment plan for a database
export function useDeploymentPlan(databaseName: string) {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.deploymentPlan(databaseName),
    queryFn: () => databaseService.getDeploymentPlan(databaseName),
    enabled: !!databaseName,
  })
}

// Fetch audit trail for database operations
export function useAuditTrail() {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.auditTrail(),
    queryFn: () => databaseService.getAuditTrail(),
  })
}

// Get permissions for a specific database role
export function useRolePermissions(roleId: string) {
  const { databaseService } = useServices()
  return useQuery({
    queryKey: databaseQueryKeys.rolePermissions(roleId),
    queryFn: () => databaseService.getRolePermissions(roleId),
    enabled: !!roleId,
  })
}

// Automated standardization mutation
export function useAutoStandardize() {
  const { databaseService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (variables: { database_name: string; dry_run?: boolean }) =>
      databaseService.standardizeDatabaseRoles(variables.database_name),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: databaseQueryKeys.status(variables.database_name) })
    },
  })
}

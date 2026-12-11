export const databaseQueryKeys = {
  all: ['databases'] as const,
  lists: () => [...databaseQueryKeys.all, 'list'] as const,
  unmanaged: () => [...databaseQueryKeys.all, 'unmanaged'] as const,
  roles: () => [...databaseQueryKeys.all, 'roles'] as const,
  status: (databaseName: string) => [...databaseQueryKeys.all, 'status', databaseName] as const,
  statusBulkAll: () => [...databaseQueryKeys.all, 'status-bulk'] as const,
  statusBulk: (databaseNames: string[]) =>
    [...databaseQueryKeys.statusBulkAll(), ...[...databaseNames].sort()] as const,
  deploymentPlan: (databaseName: string) => [...databaseQueryKeys.all, 'deployment-plan', databaseName] as const,
  auditTrail: () => [...databaseQueryKeys.all, 'audit-trail'] as const,
  rolePermissions: (roleId: string) => [...databaseQueryKeys.all, 'role-permissions', roleId] as const,
  standardizedRoles: () => [...databaseQueryKeys.all, 'standardized-roles'] as const,
  standardizedGrants: () => [...databaseQueryKeys.all, 'standardized-grants'] as const,
  schemas: (databaseName: string) => [...databaseQueryKeys.all, 'schemas', databaseName] as const,
  tables: (databaseName: string, schemaName: string) =>
    [...databaseQueryKeys.all, 'tables', databaseName, schemaName] as const,
  columns: (databaseName: string, schemaName: string, tableName: string) =>
    [...databaseQueryKeys.all, 'columns', databaseName, schemaName, tableName] as const,
  databaseRoleNames: (databaseName: string) =>
    [...databaseQueryKeys.all, 'role-names', databaseName] as const,
  accountRoleMappings: () => [...databaseQueryKeys.all, 'account-role-mappings'] as const,
}

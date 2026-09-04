import { DatabaseRoleStatus, RoleCount } from '@/types/database'

export class DatabaseStatus {
  constructor(private data: DatabaseRoleStatus) { }

  get databaseName(): string {
  return this.data.database_name
  }

  get overallStatus(): string {
  return this.data.status
  }

  get dbRoles(): RoleCount {
  return this.data.db_roles
  }

  get dbGrants(): RoleCount {
  return this.data.db_grants
  }

  get dbPermissions(): RoleCount {
  return this.data.db_permissions
  }

  get schemaRoles(): RoleCount {
  return this.data.schema_roles
  }

  get schemaGrants(): RoleCount {
  return this.data.schema_grants
  }

  get schemaPermissions(): RoleCount {
  return this.data.schema_permissions
  }

  get nonStandardRolesCount(): number {
  return this.data.non_standard_roles_count
  }

  get needsDeployment(): boolean {
  return (
      this.data.db_roles.status !== '✓' ||
      this.data.db_grants.status !== '✓' ||
      this.data.db_permissions.status !== '✓' ||
      this.data.schema_roles.status !== '✓' ||
      this.data.schema_grants.status !== '✓' ||
      this.data.schema_permissions.status !== '✓'
  )
  }

  get needsStandardization(): boolean {
  return this.data.non_standard_roles_count > 0
  }

  get isHealthy(): boolean {
  return (
      this.data.db_roles.status === '✓' &&
      this.data.db_grants.status === '✓' &&
      this.data.db_permissions.status === '✓' &&
      this.data.schema_roles.status === '✓' &&
      this.data.schema_grants.status === '✓' &&
      this.data.schema_permissions.status === '✓' &&
      this.data.non_standard_roles_count === 0
  )
  }

  get complianceScore(): number {
  const checks = [
      this.data.db_roles,
      this.data.db_grants,
      this.data.db_permissions,
      this.data.schema_roles,
      this.data.schema_grants,
      this.data.schema_permissions,
  ]
  const healthyChecks = checks.filter(c => c.status === '✓').length
  const totalChecks = checks.length

  let score = (healthyChecks / totalChecks) * 100
  if (this.data.non_standard_roles_count > 0) {
      score -= Math.min(20, this.data.non_standard_roles_count * 2)
  }
  return Math.max(0, Math.round(score))
  }
}

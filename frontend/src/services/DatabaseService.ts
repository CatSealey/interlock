import { BaseApiService } from './BaseApiService'
import { DatabaseStatus } from '@/models/DatabaseStatus'
import type {
  DatabaseRole,
  DatabaseRoleStatus,
  StandardizedRole,
  StandardizedGrant,
  DeploymentPlan,
  DeployResponse,
  AuditTrail,
  PermissionCounts,
  RolePermission,
} from '@/types/database'

export class DatabaseService extends BaseApiService {
  protected readonly basePath = '/api/v1/rbac' // Note: Backend paths seem grouped under rbac

  public async getManagedDatabases() {
    const response = await this.get<{ databases: Array<{ database_name: string, is_managed: boolean }>, total_count: number }>('/databases')
    return response.data
  }

  public async getUnmanagedDatabases() {
    const response = await this.get<{ databases: string[], total_count: number }>('/databases/unmanaged')
    return response.data
  }

  public async manageDatabase(databaseName: string, isManaged: boolean) {
    const response = await this.post<{ database_name: string, is_managed: boolean, action: string }>('/databases/manage', {
      database_name: databaseName,
      is_managed: isManaged,
    })
    return response.data
  }

  public async getDatabaseRoles() {
    const response = await this.get<{ roles: DatabaseRole[], total_count: number }>('/database-roles')
    return response.data
  }

  public async createDatabaseRole(role: Omit<DatabaseRole, 'id' | 'created_at'>) {
    const response = await this.post<DatabaseRole>('/database-roles', role)
    return response.data
  }

  public async updateDatabaseRole(role: DatabaseRole) {
    const response = await this.put<DatabaseRole>(`/database-roles/${role.id}`, role)
    return response.data
  }

  public async deleteDatabaseRole(roleId: string) {
    await this.delete(`/database-roles/${roleId}`)
  }

  public async getDatabaseRoleStatus(databaseName: string): Promise<DatabaseStatus> {
    const response = await this.get<DatabaseRoleStatus>(`/database-roles/status/${databaseName}`)
    return new DatabaseStatus(response.data)
  }

  public async getDatabaseRoleStatusBulk(databaseNames: string[]): Promise<Record<string, DatabaseStatus>> {
    if (databaseNames.length === 0) return {}
    const response = await this.post<{ databases: DatabaseRoleStatus[] }>('/database-roles/status/bulk', {
      database_names: databaseNames,
    })
    return Object.fromEntries(
      response.data.databases.map((row) => [row.database_name, new DatabaseStatus(row)]),
    )
  }

  public async getPermissionCounts() {
    const response = await this.get<PermissionCounts>('/database-roles/permission-counts')
    return response.data
  }

  public async deployDatabaseRoles(databaseName: string) {
    const response = await this.post<DeployResponse>(`/database-roles/${databaseName}/deploy`)
    if (!response.data.success) {
      const detail = response.data.errors?.length ? `: ${response.data.errors.join('; ')}` : ''
      throw new Error(`${response.data.message || `Deployment to ${databaseName} failed`}${detail}`)
    }
    return response.data
  }

  public async standardizeDatabaseRoles(databaseName: string) {
    const response = await this.post(`/database-roles/${databaseName}/standardize`)
    return response.data
  }

  public async offboardDatabaseRoles(databaseName: string) {
    const response = await this.post(`/database-roles/${databaseName}/offboard`)
    return response.data
  }

  public async getStandardizedRolesCatalog() {
    const response = await this.get<{ roles: StandardizedRole[], total_count: number }>('/database-roles/standardized/catalog')
    return response.data
  }

  public async getStandardizedGrantsCatalog() {
    const response = await this.get<{ grants: StandardizedGrant[], total_count: number }>('/database-roles/standardized/grants')
    return response.data
  }

  public async getRolePermissions(roleId: string) {
    const response = await this.get<RolePermission[]>(`/database-roles/${roleId}/permissions`)
    return response.data
  }

  public async saveStandardizedRole(role: StandardizedRole) {
    const response = await this.post<StandardizedRole>('/database-roles/standardized/role', role)
    return response.data
  }

  public async toggleStandardizedRoleActive(roleId: string, isActive: boolean, reason?: string) {
    const response = await this.put(`/database-roles/standardized/role/${roleId}/toggle`, null, {
      params: { is_active: isActive, reason: reason || null },
    })
    return response.data
  }

  public async deleteStandardizedRole(roleId: string, reason?: string) {
    const response = await this.delete(`/database-roles/standardized/role/${roleId}`, {
      params: { reason: reason || null },
    })
    return response.data
  }

  public async getDeploymentPlan(databaseName: string) {
    const response = await this.get<DeploymentPlan>(`/database-roles/standardized/deployment-plan/${databaseName}`)
    return response.data
  }

  public async getAuditTrail() {
    const response = await this.get<AuditTrail>('/database-roles/standardized/audit-trail')
    return response.data
  }
}

export const databaseService = new DatabaseService()

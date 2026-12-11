import { BaseApiService } from './BaseApiService'
import type { RLSPolicy, CoverageStats } from '@/types/rls'

export class RLSService extends BaseApiService {
  protected readonly basePath = '/api/v1/rls'

  public async getPolicies() {
    const response = await this.get<RLSPolicy[]>('/policies')
    return response.data
  }

  public async getStats() {
    const response = await this.get<CoverageStats>('/stats')
    return response.data
  }

  public async createPolicy(request: {
    policy_name: string
    database_name: string
    schema_name: string
    table_name: string
    expression: string
    policy_type?: string
    columns_affected?: string[]
    description?: string
    owner?: string
    owner_role_type?: string
  }) {
    const response = await this.post<RLSPolicy>('/policies', request)
    return response.data
  }

  public async getLookupSchemas() {
    const response = await this.get<Record<string, { table: string; columns: string[] }>>('/lookup-schemas')
    return response.data
  }

  public async createAssignment(request: { policy_name: string; grantee_type: string; grantee_name: string; assignment_reason?: string }) {
    const response = await this.post('/assignments', request)
    return response.data
  }
}

export const rlsService = new RLSService()

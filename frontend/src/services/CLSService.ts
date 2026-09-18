import { BaseApiService } from './BaseApiService'
import type { CLSPolicy } from '@/types/cls'

export class CLSService extends BaseApiService {
    protected readonly basePath = '/api/v1/cls'

    public async getPolicies() {
        const response = await this.get<CLSPolicy[]>('/policies')
        return response.data
    }

    public async createPolicy(request: {
        table_name: string
        policy_name: string
        database_name?: string
        schema_name?: string
        description?: string
        owner?: string
        owner_role_type?: string
    }) {
        const response = await this.post<CLSPolicy>('/policies', request)
        return response.data
    }

    public async addColumn(policyId: string, request: { table_name: string; column_name: string; data_type: string; sensitivity_level: string; contains_pii: boolean }) {
        const response = await this.post<CLSPolicy>(`/policies/${policyId}/columns`, request)
        return response.data
    }

    public async createMaskingRule(policyId: string, request: { column_id: string; strategy: string; parameters: Record<string, unknown> }) {
        const response = await this.post(`/policies/${policyId}/masking-rules`, request)
        return response.data
    }
}

export const clsService = new CLSService()

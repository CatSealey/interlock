import { BaseApiService } from './BaseApiService'
import type { GrantAction } from '@/types/grants'
import type { RoleGrantsResponse } from '@/types/rbac'

export class GrantsService extends BaseApiService {
    protected readonly basePath = '/api/v1/rbac/roles'

    public async getRoleGrants(roleName: string) {
        const response = await this.get<RoleGrantsResponse>(`/${encodeURIComponent(roleName)}/grants`)
        return response.data.grants.map((grant) => ({
            role_name: response.data.role_name,
            privilege: grant.privilege,
            granted_to: grant.object_name ? `${grant.object_type}: ${grant.object_name}` : grant.object_type,
            grant_option: grant.with_grant_option,
        }))
    }

    public async modifyGrant(action: GrantAction) {
        const method = action.action === 'ADD' ? 'post' : 'delete'
        const payload = {
            privilege: action.privilege,
            target_role: action.target_role,
            dry_run: action.dry_run,
        }

        if (method === 'post') {
            const response = await this.post(`/${action.role_name}/grants`, payload)
            return response.data
        } else {
            const response = await this.delete(`/${action.role_name}/grants`, { data: payload })
            return response.data
        }
    }

    public async bulkGrantOperation(actions: GrantAction[]) {
        const response = await this.post('/grants/bulk', { actions })
        return response.data
    }
}

export const grantsService = new GrantsService()

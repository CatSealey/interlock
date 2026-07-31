import { BaseApiService } from './BaseApiService'
import type { Grant, GrantAction } from '@/types/grants'

export class GrantsService extends BaseApiService {
  protected readonly basePath = '/api/v1/rbac/roles'

  public async getRoleGrants(roleName: string) {
  const response = await this.get<Grant[]>(`/${roleName}/grants`)
  return response.data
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

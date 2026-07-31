import { BaseApiService } from './BaseApiService'
import type { NetworkPolicy, AuthPolicy } from '@/types/auth-network'

export class AuthNetworkService extends BaseApiService {
  protected readonly basePath = '/api/v1/auth_network'

  public async getNetworkPolicies() {
  const response = await this.get<NetworkPolicy[]>('/network-policies')
  return response.data
  }

  public async getAuthPolicies() {
  const response = await this.get<AuthPolicy[]>('/auth-policies')
  return response.data
  }
}

export const authNetworkService = new AuthNetworkService()

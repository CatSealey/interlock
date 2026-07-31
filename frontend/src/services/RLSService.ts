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
}

export const rlsService = new RLSService()

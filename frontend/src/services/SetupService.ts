import { BaseApiService } from './BaseApiService'
import type { SetupStatusResponse, OperationResponse } from '@/types/setup'
import type { EnvironmentMetadataResponse } from '@/types/provider'

export class SetupService extends BaseApiService {
  protected readonly basePath = '/api/v1/setup'

  public async getStatus() {
  const response = await this.get<SetupStatusResponse>('/status')
  return response.data
  }

  public async getEnvironment() {
  const response = await this.get<EnvironmentMetadataResponse>('/environment')
  return response.data
  }

  public async createDatabase() {
  const response = await this.post<OperationResponse>('/stage-2/database')
  return response.data
  }

  public async createControlTables() {
  const response = await this.post<OperationResponse>('/stage-3/control-tables')
  return response.data
  }

  public async verifyPermissions() {
  const response = await this.post<OperationResponse>('/permissions/verify')
  return response.data
  }
}

export const setupService = new SetupService()

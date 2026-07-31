import { BaseApiService } from './BaseApiService'
import type { SoDConstraint, SoDViolation } from '@/types/sod'
import type { OperationResponse } from '@/types/setup'

export class SoDService extends BaseApiService {
  protected readonly basePath = '/api/v1/sod'

  public async getConstraints() {
  const response = await this.get<SoDConstraint[]>('/constraints')
  return response.data
  }

  public async getViolations() {
  const response = await this.get<SoDViolation[]>('/violations')
  return response.data
  }

  public async createConstraint(data: Partial<SoDConstraint>) {
  const response = await this.post<OperationResponse>('/constraints', data)
  return response.data
  }

  public async deleteConstraint(name: string) {
  const response = await this.delete<OperationResponse>(`/constraints/${name}`)
  return response.data
  }

  public async resolveViolation(data: { violation_id: string; resolution_notes: string }) {
  const response = await this.post<OperationResponse>('/violations/resolve', data)
  return response.data
  }
}

export const sodService = new SoDService()

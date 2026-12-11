import { BaseApiService } from './BaseApiService'
import type {
  DdlPlan,
  ExecutionOutcome,
  IdentityCollision,
  ProvisioningArchetype,
  ProvisioningRequest,
  ProvisioningRequestPayload,
} from '@/types/user-governance'

/** User Provisioning tab: archetypes, dry-run DDL, staging and execution. */
export class ProvisioningService extends BaseApiService {
  protected readonly basePath = '/api/v1/user-provisioning'

  public async getArchetypes(): Promise<ProvisioningArchetype[]> {
    const response = await this.get<ProvisioningArchetype[]>('/archetypes')
    return response.data
  }

  public async buildPlan(payload: ProvisioningRequestPayload): Promise<DdlPlan> {
    const response = await this.post<DdlPlan>('/plan', payload)
    return response.data
  }

  public async checkCollisions(userName: string, email: string): Promise<IdentityCollision[]> {
    const response = await this.get<IdentityCollision[]>('/collisions', {
      params: { user_name: userName, email },
    })
    return response.data
  }

  public async provision(payload: ProvisioningRequestPayload): Promise<ExecutionOutcome> {
    const response = await this.post<ExecutionOutcome>('/execute', payload)
    return response.data
  }

  public async getRequests(): Promise<ProvisioningRequest[]> {
    const response = await this.get<ProvisioningRequest[]>('/requests')
    return response.data
  }

  public async stageRequest(payload: ProvisioningRequestPayload): Promise<ProvisioningRequest> {
    const response = await this.post<ProvisioningRequest>('/requests', payload)
    return response.data
  }

  public async approveRequest(requestId: string, approver: string): Promise<ProvisioningRequest> {
    const response = await this.post<ProvisioningRequest>(
      `/requests/${encodeURIComponent(requestId)}/approve`,
      { approver },
    )
    return response.data
  }

  public async executeRequest(requestId: string): Promise<ExecutionOutcome> {
    const response = await this.post<ExecutionOutcome>(
      `/requests/${encodeURIComponent(requestId)}/execute`,
    )
    return response.data
  }
}

export const provisioningService = new ProvisioningService()

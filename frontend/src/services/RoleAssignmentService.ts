import { BaseApiService } from './BaseApiService'
import type {
  ApproverRole,
  ExceptionRequestPayload,
  ExpiredRevocationResult,
  RoleAssignmentPayload,
  RoleAssignmentResult,
  SoDException,
  SoDScreening,
  TimeBoundAssignment,
} from '@/types/user-governance'

/** Role & SoD Assignment tab: screening, time-bound grants, exception workbench. */
export class RoleAssignmentService extends BaseApiService {
  protected readonly basePath = '/api/v1/user-roles'

  public async screen(userName: string, proposedRole: string): Promise<SoDScreening> {
    const response = await this.get<SoDScreening>('/screening', {
      params: { user_name: userName, proposed_role: proposedRole },
    })
    return response.data
  }

  public async assignRole(payload: RoleAssignmentPayload): Promise<RoleAssignmentResult> {
    const response = await this.post<RoleAssignmentResult>('/assignments', payload)
    return response.data
  }

  public async getTimeBoundAssignments(userName?: string): Promise<TimeBoundAssignment[]> {
    const response = await this.get<TimeBoundAssignment[]>('/assignments/time-bound', {
      params: userName ? { user_name: userName } : undefined,
    })
    return response.data
  }

  public async revokeExpired(): Promise<ExpiredRevocationResult> {
    const response = await this.post<ExpiredRevocationResult>('/assignments/revoke-expired')
    return response.data
  }

  public async getExceptions(userName?: string): Promise<SoDException[]> {
    const response = await this.get<SoDException[]>('/exceptions', {
      params: userName ? { user_name: userName } : undefined,
    })
    return response.data
  }

  public async requestException(payload: ExceptionRequestPayload): Promise<SoDException> {
    const response = await this.post<SoDException>('/exceptions', payload)
    return response.data
  }

  public async approveException(
    exceptionId: string,
    approver: string,
    approverRole: ApproverRole,
  ): Promise<SoDException> {
    const response = await this.post<SoDException>(
      `/exceptions/${encodeURIComponent(exceptionId)}/approve`,
      { approver, approver_role: approverRole },
    )
    return response.data
  }

  public async rejectException(
    exceptionId: string,
    approver: string,
    reason: string,
  ): Promise<SoDException> {
    const response = await this.post<SoDException>(
      `/exceptions/${encodeURIComponent(exceptionId)}/reject`,
      { approver, reason },
    )
    return response.data
  }
}

export const roleAssignmentService = new RoleAssignmentService()

import { BaseApiService } from './BaseApiService'
import type {
  CredentialHealth,
  CredentialPolicy,
  CredentialRosterEntry,
  DdlPlan,
  EnforcementResult,
  ExecutionOutcome,
  KeyRotation,
  StageKeyPayload,
} from '@/types/user-governance'

/** Credentials & Tokens tab: roster, dual-key rotation, ceiling enforcement. */
export class CredentialGovernanceService extends BaseApiService {
  protected readonly basePath = '/api/v1/user-credentials'

  public async getPolicy(): Promise<CredentialPolicy> {
    const response = await this.get<CredentialPolicy>('/policy')
    return response.data
  }

  public async getHealth(): Promise<CredentialHealth> {
    const response = await this.get<CredentialHealth>('/health')
    return response.data
  }

  public async getRoster(): Promise<CredentialRosterEntry[]> {
    const response = await this.get<CredentialRosterEntry[]>('/roster')
    return response.data
  }

  public async auditPasswords(): Promise<CredentialRosterEntry[]> {
    const response = await this.get<CredentialRosterEntry[]>('/password-audit')
    return response.data
  }

  public async getRotation(userName: string): Promise<KeyRotation | null> {
    const response = await this.get<KeyRotation | null>(
      `/rotations/${encodeURIComponent(userName)}`,
    )
    return response.data
  }

  public async buildRotationPlan(userName: string, payload: StageKeyPayload): Promise<DdlPlan> {
    const response = await this.post<DdlPlan>(
      `/rotations/${encodeURIComponent(userName)}/plan`,
      payload,
    )
    return response.data
  }

  public async stageSecondaryKey(
    userName: string,
    payload: StageKeyPayload,
  ): Promise<KeyRotation> {
    const response = await this.post<KeyRotation>(
      `/rotations/${encodeURIComponent(userName)}/stage`,
      payload,
    )
    return response.data
  }

  public async verifySecondaryKey(userName: string): Promise<KeyRotation> {
    const response = await this.post<KeyRotation>(
      `/rotations/${encodeURIComponent(userName)}/verify`,
    )
    return response.data
  }

  public async completeRotation(userName: string): Promise<KeyRotation> {
    const response = await this.post<KeyRotation>(
      `/rotations/${encodeURIComponent(userName)}/complete`,
    )
    return response.data
  }

  public async enforceRotationSchedule(): Promise<EnforcementResult> {
    const response = await this.post<EnforcementResult>('/enforce-rotation-schedule')
    return response.data
  }

  public async revokeExpiredPats(): Promise<EnforcementResult> {
    const response = await this.post<EnforcementResult>('/revoke-expired-pats')
    return response.data
  }

  public async forcePasswordChange(userName: string): Promise<ExecutionOutcome> {
    const response = await this.post<ExecutionOutcome>(
      `/${encodeURIComponent(userName)}/force-password-change`,
    )
    return response.data
  }
}

export const credentialGovernanceService = new CredentialGovernanceService()

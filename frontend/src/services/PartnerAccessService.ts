import { BaseApiService } from './BaseApiService'
import type {
  DdlPlan,
  ExecutionOutcome,
  ExpirationAudit,
  MaskingVerification,
  PartnerAccount,
  PartnerSummary,
  RegisterPartnerPayload,
} from '@/types/user-governance'

/** Partner Access tab: roster, sponsorship, network isolation, teardown. */
export class PartnerAccessService extends BaseApiService {
  protected readonly basePath = '/api/v1/user-partners'

  public async getRoster(): Promise<PartnerAccount[]> {
    const response = await this.get<PartnerAccount[]>('/')
    return response.data
  }

  public async getSummary(): Promise<PartnerSummary> {
    const response = await this.get<PartnerSummary>('/summary')
    return response.data
  }

  public async getOrphanedSponsorships(): Promise<PartnerAccount[]> {
    const response = await this.get<PartnerAccount[]>('/orphaned-sponsorships')
    return response.data
  }

  public async registerPartner(payload: RegisterPartnerPayload): Promise<PartnerAccount> {
    const response = await this.post<PartnerAccount>('/', payload)
    return response.data
  }

  public async getIsolationPlan(partnerId: string): Promise<DdlPlan> {
    const response = await this.get<DdlPlan>(
      `/${encodeURIComponent(partnerId)}/isolation-plan`,
    )
    return response.data
  }

  public async applyIsolation(
    partnerId: string,
    allowedCidrBlocks: string[],
  ): Promise<PartnerAccount> {
    const response = await this.post<PartnerAccount>(
      `/${encodeURIComponent(partnerId)}/isolation`,
      { allowed_cidr_blocks: allowedCidrBlocks },
    )
    return response.data
  }

  public async verifyMasking(partnerId: string): Promise<MaskingVerification> {
    const response = await this.get<MaskingVerification>(
      `/${encodeURIComponent(partnerId)}/masking`,
    )
    return response.data
  }

  public async extendAccess(partnerId: string, days: number): Promise<PartnerAccount> {
    const response = await this.post<PartnerAccount>(
      `/${encodeURIComponent(partnerId)}/extend`,
      { days },
    )
    return response.data
  }

  public async revokeAccess(partnerId: string): Promise<ExecutionOutcome> {
    const response = await this.post<ExecutionOutcome>(
      `/${encodeURIComponent(partnerId)}/revoke`,
    )
    return response.data
  }

  public async recordAttestation(partnerId: string, attestedBy: string): Promise<PartnerAccount> {
    const response = await this.post<PartnerAccount>(
      `/${encodeURIComponent(partnerId)}/attestation`,
      { attested_by: attestedBy },
    )
    return response.data
  }

  public async reassignSponsor(
    partnerId: string,
    newSponsorEmail: string,
  ): Promise<PartnerAccount> {
    const response = await this.put<PartnerAccount>(
      `/${encodeURIComponent(partnerId)}/sponsor`,
      { new_sponsor_email: newSponsorEmail },
    )
    return response.data
  }

  public async auditExpirations(): Promise<ExpirationAudit> {
    const response = await this.post<ExpirationAudit>('/audit-expirations')
    return response.data
  }
}

export const partnerAccessService = new PartnerAccessService()

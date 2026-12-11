import { BaseApiService } from './BaseApiService'
import type {
  DdlPlan,
  ExecutionOutcome,
  ServiceAccount,
  ServiceAccountRegistration,
  ServiceAccountRegistrationPayload,
  ServiceAccountSummary,
} from '@/types/user-governance'

/** Service Accounts tab: registry, login guard, cost attribution, remediation. */
export class ServiceAccountService extends BaseApiService {
  protected readonly basePath = '/api/v1/service-accounts'

  public async getInventory(lookbackDays = 30): Promise<ServiceAccount[]> {
    const response = await this.get<ServiceAccount[]>('/', {
      params: { lookback_days: lookbackDays },
    })
    return response.data
  }

  public async getSummary(lookbackDays = 30): Promise<ServiceAccountSummary> {
    const response = await this.get<ServiceAccountSummary>('/summary', {
      params: { lookback_days: lookbackDays },
    })
    return response.data
  }

  public async getCostAttribution(lookbackDays = 30): Promise<Record<string, number>> {
    const response = await this.get<Record<string, number>>('/cost-attribution', {
      params: { lookback_days: lookbackDays },
    })
    return response.data
  }

  public async getAccount(accountName: string): Promise<ServiceAccount> {
    const response = await this.get<ServiceAccount>(`/${encodeURIComponent(accountName)}`)
    return response.data
  }

  public async registerAccount(
    payload: ServiceAccountRegistrationPayload,
  ): Promise<ServiceAccountRegistration> {
    const response = await this.post<ServiceAccountRegistration>('/registry', payload)
    return response.data
  }

  public async reassignOwner(
    accountName: string,
    applicationOwner: string,
    businessUnit?: string,
  ): Promise<ServiceAccountRegistration> {
    const response = await this.put<ServiceAccountRegistration>(
      `/${encodeURIComponent(accountName)}/owner`,
      { application_owner: applicationOwner, business_unit: businessUnit },
    )
    return response.data
  }

  public async getRemediationPlan(accountName: string, publicKey?: string): Promise<DdlPlan> {
    const response = await this.post<DdlPlan>(
      `/${encodeURIComponent(accountName)}/remediation-plan`,
      { public_key: publicKey },
    )
    return response.data
  }

  public async enforcePolicies(
    accountName: string,
    publicKey?: string,
  ): Promise<ExecutionOutcome> {
    const response = await this.post<ExecutionOutcome>(
      `/${encodeURIComponent(accountName)}/enforce`,
      { public_key: publicKey },
    )
    return response.data
  }

  public async blockBrowserLogins(accountName: string): Promise<ExecutionOutcome> {
    const response = await this.post<ExecutionOutcome>(
      `/${encodeURIComponent(accountName)}/block-browser-logins`,
    )
    return response.data
  }
}

export const serviceAccountService = new ServiceAccountService()

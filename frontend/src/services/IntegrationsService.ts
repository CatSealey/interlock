import { BaseApiService } from './BaseApiService'
import type {
  IntegrationActionResult,
  IntegrationCategory,
  IntegrationCertificates,
  IntegrationLog,
  IntegrationLogFilters,
  IntegrationLogSummary,
  IntegrationNetworkRules,
  IntegrationProvider,
  ProviderConfigRequest,
  Webhook,
  WebhookMeta,
  WebhookRequest,
} from '@/types/integrations'

/** External integrations: providers, webhooks, activity log, derived network rules. */
export class IntegrationsService extends BaseApiService {
  protected readonly basePath = '/api/v1/integrations'

  public async getProviders(category?: IntegrationCategory): Promise<IntegrationProvider[]> {
    const response = await this.get<IntegrationProvider[]>('/providers', {
      params: category ? { category } : undefined,
    })
    return response.data
  }

  public async saveProvider(provider: string, request: ProviderConfigRequest): Promise<IntegrationProvider> {
    const response = await this.put<IntegrationProvider>(`/providers/${encodeURIComponent(provider)}`, request)
    return response.data
  }

  public async deleteProvider(provider: string): Promise<void> {
    await this.delete<void>(`/providers/${encodeURIComponent(provider)}`)
  }

  public async runAction(provider: string, action: string): Promise<IntegrationActionResult> {
    const response = await this.post<IntegrationActionResult>(
      `/providers/${encodeURIComponent(provider)}/actions/${encodeURIComponent(action)}`,
    )
    return response.data
  }

  public async getWebhooks(): Promise<Webhook[]> {
    const response = await this.get<Webhook[]>('/webhooks')
    return response.data
  }

  public async getWebhookMeta(): Promise<WebhookMeta> {
    const response = await this.get<WebhookMeta>('/webhooks/meta')
    return response.data
  }

  public async createWebhook(request: WebhookRequest): Promise<Webhook> {
    const response = await this.post<Webhook>('/webhooks', request)
    return response.data
  }

  public async updateWebhook(name: string, request: WebhookRequest): Promise<Webhook> {
    const response = await this.put<Webhook>(`/webhooks/${encodeURIComponent(name)}`, request)
    return response.data
  }

  public async deleteWebhook(name: string): Promise<void> {
    await this.delete<void>(`/webhooks/${encodeURIComponent(name)}`)
  }

  public async testWebhook(name: string): Promise<IntegrationActionResult> {
    const response = await this.post<IntegrationActionResult>(`/webhooks/${encodeURIComponent(name)}/test`)
    return response.data
  }

  public async getLogs(filters?: IntegrationLogFilters): Promise<IntegrationLog[]> {
    const response = await this.get<IntegrationLog[]>('/logs', { params: filters })
    return response.data
  }

  public async getLogSummary(): Promise<IntegrationLogSummary> {
    const response = await this.get<IntegrationLogSummary>('/logs/summary')
    return response.data
  }

  public async getNetworkRules(): Promise<IntegrationNetworkRules> {
    const response = await this.get<IntegrationNetworkRules>('/network-rules')
    return response.data
  }

  public async getCertificates(): Promise<IntegrationCertificates> {
    const response = await this.get<IntegrationCertificates>('/certificates')
    return response.data
  }
}

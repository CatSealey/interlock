import { BaseApiService } from './BaseApiService'
import type { AutoRevokeConfig, AutoRevokeExecution, GuardrailRule, ExpiredGrant } from '@/types/auto-revoke'

export class AutoRevokeService extends BaseApiService {
  protected readonly basePath = '/api/v1/rbac'

  public async getConfig() {
  const response = await this.get<AutoRevokeConfig>('/auto-revoke/config')
  return response.data
  }

  public async updateConfig(config: Partial<AutoRevokeConfig>) {
  const response = await this.put<AutoRevokeConfig>('/auto-revoke/config', config)
  return response.data
  }

  public async getGuardrailRules() {
  const response = await this.get<{ rules: Array<Record<string, any>> }>('/guardrails')
  // Map rule_id -> id and enabled -> is_active for component compatibility
  return (response.data.rules || []).map((r) => ({
      id: r.rule_id as string,
      name: r.name as string,
      description: r.description as string,
      rule_type: r.rule_type as any,
      condition: r.condition as Record<string, unknown>,
      action: (r.action || 'WARN').toUpperCase() as any,
      is_active: r.enabled as boolean,
      created_at: r.created_at as string
  })) as GuardrailRule[]
  }

  public async createGuardrailRule(rule: Partial<GuardrailRule>) {
  // Map frontend fields back to backend GlueRuleRequest
  const payload = {
      rule_id: rule.id || `RULE_${Math.random().toString(36).substr(2, 9).toUpperCase()}`,
      name: rule.name,
      description: rule.description,
      rule_type: rule.rule_type,
      enabled: rule.is_active !== false,
      condition: rule.condition || {},
      action: (rule.action || 'WARN').toLowerCase(),
      severity: 'medium',
      tags: []
  }
  const response = await this.post('/guardrails', payload)
  return response.data
  }

  public async deleteGuardrailRule(ruleId: string) {
  await this.delete(`/guardrails/${ruleId}`)
  }

  public async getExpiredGrants() {
  const response = await this.get<{ expired: Array<Record<string, any>> }>('/auto-revoke/status')
  // Map response to ExpiredGrant interface
  return (response.data.expired || []).map((e) => ({
      role_name: e.role as string,
      user_name: e.grantee as string,
      expiration_date: e.expired_at as string,
      days_until_expiration: -e.days_overdue as number
  })) as ExpiredGrant[]
  }

  // The API reads dry_run from the query string and defaults it to true; sending
  // it in the body (as before) was ignored, so a "real" revoke ran as a dry run.
  public async triggerAutoRevoke(options: { dry_run?: boolean } = {}) {
  const response = await this.post<AutoRevokeExecution>('/auto-revoke/trigger', undefined, {
    params: { dry_run: options.dry_run ?? true },
  })
  return response.data
  }
}

export const autoRevokeService = new AutoRevokeService()

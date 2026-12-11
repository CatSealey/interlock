export type ConfigValue = string | boolean

export type IntegrationCategory = 'notifications' | 'data_tools' | 'identity_providers'

export interface IntegrationFieldSpec {
  key: string
  label: string
  kind: 'text' | 'url' | 'bool' | 'textarea'
  placeholder: string
  default?: ConfigValue | null
}

export interface IntegrationProvider {
  provider: string
  label: string
  category: IntegrationCategory
  fields: IntegrationFieldSpec[]
  /** Names of secrets that must be provisioned out-of-band; values are never handled by the API. */
  secret_fields: string[]
  actions: string[]
  configured: boolean
  enabled: boolean
  status: 'NOT_CONFIGURED' | 'CONFIGURED' | 'DISABLED'
  config: Record<string, ConfigValue>
  secrets_managed_by_api: boolean
  last_updated?: string | null
}

export interface ProviderConfigRequest {
  config: Record<string, ConfigValue>
  enabled: boolean
}

export interface IntegrationActionResult {
  provider: string
  action: string
  status: 'not_implemented' | 'not_configured' | string
  executed: boolean
  simulated: boolean
  message: string
}

export interface WebhookRequest {
  name: string
  target_url: string
  auth_method: string
  body_template: string
  max_retries: number
  backoff_multiplier: number
  events: string[]
  enabled: boolean
}

export interface Webhook {
  name: string
  target_url_masked: string
  auth_method: string
  body_template: string
  max_retries: number
  backoff_multiplier: number
  events: string[]
  enabled: boolean
  status: string
  secrets_managed_by_api: boolean
}

export interface WebhookMeta {
  events: string[]
  auth_methods: string[]
}

export interface IntegrationLog {
  log_id: string
  integration_name: string
  action: string
  status: string
  message?: string | null
  error_message?: string | null
  timestamp?: string | null
}

export interface IntegrationLogFilters {
  integration?: string
  action?: string
  status?: string
}

export interface IntegrationLogSummary {
  total_events: number
  success_count: number
  failure_count: number
  success_rate?: number | null
  by_action: Record<string, number>
}

export interface IntegrationNetworkRule {
  rule_name: string
  destination: string
  ports: number[]
  protocol: string
  status: string
  enforced: boolean
}

export interface IntegrationNetworkRules {
  rules: IntegrationNetworkRule[]
  enforcement_supported: boolean
  note: string
}

export interface IntegrationCertificates {
  supported: boolean
  certificates: Record<string, string>[]
  note: string
}

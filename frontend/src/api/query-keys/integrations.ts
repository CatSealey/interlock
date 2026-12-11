export const integrationsQueryKeys = {
  all: ['integrations'] as const,
  providers: (category?: string) => [...integrationsQueryKeys.all, 'providers', category ?? 'all'] as const,
  webhooks: () => [...integrationsQueryKeys.all, 'webhooks'] as const,
  webhookMeta: () => [...integrationsQueryKeys.all, 'webhook-meta'] as const,
  logs: (filters?: { integration?: string; action?: string; status?: string }) =>
    [...integrationsQueryKeys.all, 'logs', filters ?? {}] as const,
  logSummary: () => [...integrationsQueryKeys.all, 'log-summary'] as const,
  networkRules: () => [...integrationsQueryKeys.all, 'network-rules'] as const,
  certificates: () => [...integrationsQueryKeys.all, 'certificates'] as const,
}

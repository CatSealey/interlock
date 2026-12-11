import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { integrationsQueryKeys } from '@/api/query-keys'
import type {
  IntegrationCategory,
  IntegrationLogFilters,
  ProviderConfigRequest,
  WebhookRequest,
} from '@/types/integrations'

export function useIntegrationProviders(category?: IntegrationCategory) {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.providers(category),
    queryFn: () => integrationsService.getProviders(category),
    staleTime: 30000,
  })
}

export function useSaveProvider() {
  const { integrationsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ provider, request }: { provider: string; request: ProviderConfigRequest }) =>
      integrationsService.saveProvider(provider, request),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: integrationsQueryKeys.all }),
  })
}

export function useDeleteProvider() {
  const { integrationsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (provider: string) => integrationsService.deleteProvider(provider),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: integrationsQueryKeys.all }),
  })
}

export function useRunProviderAction() {
  const { integrationsService } = useServices()
  return useMutation({
    mutationFn: ({ provider, action }: { provider: string; action: string }) =>
      integrationsService.runAction(provider, action),
  })
}

export function useWebhooks() {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.webhooks(),
    queryFn: () => integrationsService.getWebhooks(),
    staleTime: 30000,
  })
}

export function useWebhookMeta() {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.webhookMeta(),
    queryFn: () => integrationsService.getWebhookMeta(),
    staleTime: 600000,
  })
}

export function useSaveWebhook() {
  const { integrationsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ request, existing }: { request: WebhookRequest; existing: boolean }) =>
      existing
        ? integrationsService.updateWebhook(request.name, request)
        : integrationsService.createWebhook(request),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: integrationsQueryKeys.all }),
  })
}

export function useDeleteWebhook() {
  const { integrationsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (name: string) => integrationsService.deleteWebhook(name),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: integrationsQueryKeys.all }),
  })
}

export function useTestWebhook() {
  const { integrationsService } = useServices()
  return useMutation({ mutationFn: (name: string) => integrationsService.testWebhook(name) })
}

export function useIntegrationLogs(filters?: IntegrationLogFilters) {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.logs(filters),
    queryFn: () => integrationsService.getLogs(filters),
    staleTime: 15000,
  })
}

export function useIntegrationLogSummary() {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.logSummary(),
    queryFn: () => integrationsService.getLogSummary(),
    staleTime: 15000,
  })
}

export function useIntegrationNetworkRules() {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.networkRules(),
    queryFn: () => integrationsService.getNetworkRules(),
    staleTime: 30000,
  })
}

export function useIntegrationCertificates() {
  const { integrationsService } = useServices()
  return useQuery({
    queryKey: integrationsQueryKeys.certificates(),
    queryFn: () => integrationsService.getCertificates(),
    staleTime: 600000,
  })
}

import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import Integrations from '@/pages/Integrations'

vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useIntegrations', () => ({
  useIntegrationProviders: () => ({ data: [], isLoading: false, error: null }),
  useSaveProvider: () => ({ mutate: vi.fn(), isPending: false }),
  useDeleteProvider: () => ({ mutate: vi.fn(), isPending: false }),
  useRunProviderAction: () => ({ mutate: vi.fn(), isPending: false }),
  useWebhooks: () => ({ data: [], isLoading: false, error: null }),
  useWebhookMeta: () => ({ data: { events: ['Role Created'], auth_methods: ['None'] } }),
  useSaveWebhook: () => ({ mutate: vi.fn(), isPending: false }),
  useDeleteWebhook: () => ({ mutate: vi.fn(), isPending: false }),
  useTestWebhook: () => ({ mutate: vi.fn(), isPending: false }),
  useIntegrationLogs: () => ({ data: [], isLoading: false, error: null }),
  useIntegrationLogSummary: () => ({ data: undefined }),
  useIntegrationNetworkRules: () => ({ data: undefined, isLoading: false, error: null }),
  useIntegrationCertificates: () => ({ data: undefined, isLoading: false, error: null }),
}))
vi.mock('@/hooks/useCredentialGovernance', () => ({
  useCredentialRoster: () => ({ data: [], isLoading: false, error: null }),
  useCredentialHealth: () => ({ data: undefined }),
}))

describe('Integrations page', () => {
  it('renders the shell and switches tabs without crashing', () => {
    render(<Integrations />)
    expect(screen.getByText('External Integrations')).toBeInTheDocument()
    expect(screen.getByText('No integrations available.')).toBeInTheDocument()
    fireEvent.click(screen.getByText('Custom Webhooks'))
    expect(screen.getByText('No webhooks configured yet.')).toBeInTheDocument()
    fireEvent.click(screen.getByText('Audit Log'))
    expect(screen.getByText('No integration activity recorded.')).toBeInTheDocument()
  })
})

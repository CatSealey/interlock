import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ProviderPanel } from '@/components/integrations/ProviderPanel'

const saveMutate = vi.fn()
const actionMutate = vi.fn()
let providersState: { data?: unknown; isLoading: boolean; error: Error | null }

vi.mock('@/hooks/useIntegrations', () => ({
  useIntegrationProviders: () => providersState,
  useSaveProvider: () => ({ mutate: saveMutate, isPending: false, isSuccess: false, isError: false }),
  useDeleteProvider: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
  useRunProviderAction: () => ({ mutate: actionMutate, isPending: false, isError: false }),
}))

const slack = {
  provider: 'slack', label: 'Slack', category: 'notifications',
  fields: [{ key: 'channel', label: 'Channel', kind: 'text', placeholder: '#alerts' }],
  secret_fields: ['webhook_url'], actions: ['test'], configured: true, enabled: true,
  status: 'CONFIGURED', config: { channel: '#sec' }, secrets_managed_by_api: false,
  last_updated: '2026-01-01T00:00:00Z',
}

const renderPanel = () =>
  render(<ProviderPanel category="notifications" title="Notification Channels" subtitle="s" icon={null} />)

describe('ProviderPanel', () => {
  beforeEach(() => {
    saveMutate.mockClear()
    actionMutate.mockClear()
    providersState = { data: [slack], isLoading: false, error: null }
  })

  it('shows saved config, secret notice and saves only non-secret fields', () => {
    renderPanel()
    expect(screen.getByDisplayValue('#sec')).toBeInTheDocument()
    expect(screen.getByText(/Secrets are not stored by this page: webhook_url/)).toBeInTheDocument()
    fireEvent.click(screen.getByText('Save Configuration'))
    expect(saveMutate).toHaveBeenCalledWith({
      provider: 'slack', request: { config: { channel: '#sec' }, enabled: true },
    })
  })

  it('reports a not-implemented action result instead of success', () => {
    actionMutate.mockImplementation((_v, opts) =>
      opts.onSuccess({ provider: 'slack', action: 'test', status: 'not_implemented', executed: false,
        simulated: false, message: 'not implemented here' }))
    renderPanel()
    fireEvent.click(screen.getByText('Test Connection'))
    expect(screen.getByText(/not implemented here/)).toBeInTheDocument()
  })

  it('renders error and empty states', () => {
    providersState = { data: undefined, isLoading: false, error: new Error('boom') }
    const { unmount } = renderPanel()
    expect(screen.getByText('boom')).toBeInTheDocument()
    unmount()
    providersState = { data: [], isLoading: false, error: null }
    renderPanel()
    expect(screen.getByText('No integrations available.')).toBeInTheDocument()
  })
})

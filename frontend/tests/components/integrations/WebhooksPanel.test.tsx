import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { WebhooksPanel } from '@/components/integrations/WebhooksPanel'

const saveMutate = vi.fn()

vi.mock('@/hooks/useIntegrations', () => ({
  useWebhooks: () => ({
    data: [{ name: 'hook1', target_url_masked: 'https://a.com/***', auth_method: 'None',
      body_template: '{}', max_retries: 3, backoff_multiplier: 2, events: ['Role Created'],
      enabled: true, status: 'CONFIGURED', secrets_managed_by_api: false }],
    isLoading: false, error: null,
  }),
  useWebhookMeta: () => ({ data: { events: ['Role Created', 'Alert Raised'], auth_methods: ['None', 'API Key'] } }),
  useSaveWebhook: () => ({ mutate: saveMutate, isPending: false, isError: false }),
  useDeleteWebhook: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
  useTestWebhook: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
}))

describe('WebhooksPanel', () => {
  it('lists masked webhooks and creates a new one', () => {
    render(<WebhooksPanel />)
    expect(screen.getByText('https://a.com/***')).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Webhook name'), { target: { value: 'new_hook' } })
    fireEvent.change(screen.getByLabelText('Target URL'), { target: { value: 'https://x.io/h' } })
    fireEvent.click(screen.getByLabelText('Alert Raised'))
    fireEvent.click(screen.getByText('Save Webhook'))
    const arg = saveMutate.mock.calls[0][0]
    expect(arg.existing).toBe(false)
    expect(arg.request).toMatchObject({ name: 'new_hook', target_url: 'https://x.io/h', events: ['Alert Raised'] })
  })

  it('edit mode requires re-entering the target URL and updates', () => {
    render(<WebhooksPanel />)
    fireEvent.click(screen.getByText('Edit'))
    expect((screen.getByLabelText('Target URL') as HTMLInputElement).value).toBe('')
    expect(screen.getByText('Update Webhook')).toBeInTheDocument()
  })
})

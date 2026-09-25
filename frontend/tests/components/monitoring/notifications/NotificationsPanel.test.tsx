import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { NotificationsPanel } from '@/components/monitoring/notifications/NotificationsPanel'

const testMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useNotificationChannels: () => ({
    data: [
      {
        channel_id: 'CH_1',
        type: 'SLACK',
        endpoint_url: 'https://hooks.slack.com/services/xyz',
        min_severity: 'HIGH',
        subscribed_categories: ['RBAC_DRIFT'],
        status: 'ACTIVE',
      },
    ],
    isLoading: false,
    error: null,
  }),
  useCreateNotificationChannel: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
  useTestNotificationChannel: () => ({ mutate: testMutate, isPending: false, variables: undefined }),
  useDeliveryLog: () => ({ data: [], isLoading: false }),
}))

describe('NotificationsPanel', () => {
  it('renders live notification channels', () => {
    render(<NotificationsPanel />)
    expect(screen.getByText('SLACK')).toBeInTheDocument()
    expect(screen.getByText('ACTIVE')).toBeInTheDocument()
  })

  it('triggers a channel test', () => {
    render(<NotificationsPanel />)
    fireEvent.click(screen.getByRole('button', { name: /^Test$/i }))
    expect(testMutate).toHaveBeenCalledWith('CH_1')
  })
})

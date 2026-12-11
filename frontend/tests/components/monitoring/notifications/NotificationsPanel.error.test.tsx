import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { NotificationsPanel } from '@/components/monitoring/notifications/NotificationsPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useNotificationChannels: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useCreateNotificationChannel: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
  useTestNotificationChannel: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useDeliveryLog: () => ({ data: [], isLoading: false }),
}))

describe('NotificationsPanel error state', () => {
  it('renders an error message when channels fail to load', () => {
    render(<NotificationsPanel />)
    expect(screen.getByText(/Failed to fetch notification channels/i)).toBeInTheDocument()
  })
})

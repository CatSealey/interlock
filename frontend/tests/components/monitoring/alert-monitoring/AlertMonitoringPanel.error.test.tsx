import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AlertMonitoringPanel } from '@/components/monitoring/alert-monitoring/AlertMonitoringPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useAlerts: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useResumeAlert: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useSuspendAlert: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useModifyAlertCondition: () => ({ mutate: vi.fn(), isPending: false }),
  useTestAlertCondition: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false, data: undefined }),
}))

describe('AlertMonitoringPanel error state', () => {
  it('renders an error message when the alert fleet fails to load', () => {
    render(<AlertMonitoringPanel />)
    expect(screen.getByText(/Failed to fetch the alert fleet/i)).toBeInTheDocument()
  })
})

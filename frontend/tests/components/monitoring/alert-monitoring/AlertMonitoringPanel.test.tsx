import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AlertMonitoringPanel } from '@/components/monitoring/alert-monitoring/AlertMonitoringPanel'

const suspendMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useAlerts: () => ({
    data: {
      items: [
        {
          alert_name: 'EXCESSIVE_FAILED_LOGINS',
          schedule: 'USING CRON 0 * * * * UTC',
          condition_result: 'TRUE',
          action_result: 'SENT',
          error_message: null,
          last_evaluation_timestamp: '2026-01-01T00:00:00Z',
        },
      ],
      hasMore: false,
    },
    isLoading: false,
    isFetching: false,
    error: null,
  }),
  useResumeAlert: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useSuspendAlert: () => ({ mutate: suspendMutate, isPending: false, variables: undefined }),
  useModifyAlertCondition: () => ({ mutate: vi.fn(), isPending: false }),
  useTestAlertCondition: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false, data: undefined }),
}))

describe('AlertMonitoringPanel', () => {
  it('renders live alert data', () => {
    render(<AlertMonitoringPanel />)
    expect(screen.getByText('EXCESSIVE_FAILED_LOGINS')).toBeInTheDocument()
  })

  it('triggers alert suspension', () => {
    render(<AlertMonitoringPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Suspend/i }))
    expect(suspendMutate).toHaveBeenCalledWith('EXCESSIVE_FAILED_LOGINS')
  })
})

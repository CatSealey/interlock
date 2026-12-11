import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ConfigPanel } from '@/components/monitoring/config/ConfigPanel'

const updateMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useMonitoringConfig: () => ({
    data: {
      assigned_warehouse: 'MONITORING_WH',
      monthly_credit_cap: 1000,
      schedules: { rbac_drift: '0 * * * *' },
      log_retention_days: 365,
      current_credit_usage: 250,
    },
    isLoading: false,
    error: null,
  }),
  useUpdateMonitoringConfig: () => ({ mutate: updateMutate, isPending: false, isError: false, isSuccess: false }),
}))

describe('ConfigPanel', () => {
  it('renders the config form', () => {
    render(<ConfigPanel />)
    expect(screen.getByDisplayValue('MONITORING_WH')).toBeInTheDocument()
  })

  it('saves the updated configuration', () => {
    render(<ConfigPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Save Configuration/i }))
    expect(updateMutate).toHaveBeenCalled()
  })
})

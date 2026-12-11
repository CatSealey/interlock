import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { DashboardPanel } from '@/components/monitoring/dashboard/DashboardPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useDashboardSummary: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
}))

describe('DashboardPanel error state', () => {
  it('renders an error message when the summary fails to load', () => {
    render(<DashboardPanel />)
    expect(screen.getByText(/Failed to fetch the dashboard summary/i)).toBeInTheDocument()
  })
})

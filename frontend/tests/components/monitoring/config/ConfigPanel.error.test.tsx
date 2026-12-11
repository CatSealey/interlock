import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ConfigPanel } from '@/components/monitoring/config/ConfigPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useMonitoringConfig: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useUpdateMonitoringConfig: () => ({ mutate: vi.fn(), isPending: false, isError: false, isSuccess: false }),
}))

describe('ConfigPanel error state', () => {
  it('renders an error message when config fails to load', () => {
    render(<ConfigPanel />)
    expect(screen.getByText(/Failed to fetch monitoring configuration/i)).toBeInTheDocument()
  })
})

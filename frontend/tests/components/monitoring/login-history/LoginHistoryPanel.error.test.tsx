import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { LoginHistoryPanel } from '@/components/monitoring/login-history/LoginHistoryPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useLoginAnomalies: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useBlockIp: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
}))

describe('LoginHistoryPanel error state', () => {
  it('renders an error message when login anomalies fail to load', () => {
    render(<LoginHistoryPanel />)
    expect(screen.getByText(/Failed to fetch login anomalies/i)).toBeInTheDocument()
  })
})

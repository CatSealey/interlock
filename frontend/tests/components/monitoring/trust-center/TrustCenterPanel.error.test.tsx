import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TrustCenterPanel } from '@/components/monitoring/trust-center/TrustCenterPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useTrustFindings: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useTrustScore: () => ({ data: undefined }),
  useApproveTrustException: () => ({ mutate: vi.fn(), isPending: false, variables: undefined, isError: false }),
}))

describe('TrustCenterPanel error state', () => {
  it('renders an error message when findings fail to load', () => {
    render(<TrustCenterPanel />)
    expect(screen.getByText(/Failed to fetch Trust Center findings/i)).toBeInTheDocument()
  })
})

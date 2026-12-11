import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { RbacDriftPanel } from '@/components/monitoring/rbac-drift/RbacDriftPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useDriftFindings: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useRunDriftScan: () => ({ mutate: vi.fn(), isPending: false }),
  useRemediateFinding: () => ({ mutate: vi.fn(), isPending: false }),
  useManualActivity: () => ({ data: undefined }),
}))

describe('RbacDriftPanel error state', () => {
  it('renders an error message when findings fail to load', () => {
    render(<RbacDriftPanel />)
    expect(screen.getByText(/Failed to fetch RBAC drift findings/i)).toBeInTheDocument()
  })
})

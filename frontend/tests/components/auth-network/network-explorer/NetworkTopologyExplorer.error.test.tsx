import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { NetworkTopologyExplorer } from '@/components/auth-network/network-explorer/NetworkTopologyExplorer'

vi.mock('@/hooks/useAuthNetwork', () => ({
  useNetworkTopology: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  usePurgeStaleIp: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
}))

describe('NetworkTopologyExplorer error state', () => {
  it('renders an error message when topology fails to load', () => {
    render(<NetworkTopologyExplorer />)
    expect(screen.getByText(/Failed to fetch network topology/i)).toBeInTheDocument()
  })
})

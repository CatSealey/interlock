import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { NetworkTopologyExplorer } from '@/components/auth-network/network-explorer/NetworkTopologyExplorer'

const purgeMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useNetworkTopology: () => ({
    data: [
      {
        subnet_cidr: '203.0.113.0/24',
        policy_associations: ['OFFICE_POLICY'],
        last_active_timestamp: '2026-01-01T00:00:00Z',
        connection_count_30d: 2,
        risk_score: 'HIGH',
        risk_reason: 'Rarely used broad range',
      },
    ],
    isLoading: false,
    error: null,
  }),
  usePurgeStaleIp: () => ({ mutate: purgeMutate, isPending: false, variables: undefined }),
}))

describe('NetworkTopologyExplorer', () => {
  it('renders subnet topology data', () => {
    render(<NetworkTopologyExplorer />)
    expect(screen.getByText('203.0.113.0/24')).toBeInTheDocument()
    expect(screen.getByText('HIGH')).toBeInTheDocument()
  })

  it('triggers purge of a stale CIDR', () => {
    render(<NetworkTopologyExplorer />)
    fireEvent.click(screen.getByRole('button', { name: /Purge/i }))
    expect(purgeMutate).toHaveBeenCalledWith({ cidr: '203.0.113.0/24', request: {} })
  })
})

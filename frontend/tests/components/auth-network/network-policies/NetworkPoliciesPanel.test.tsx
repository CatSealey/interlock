import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { NetworkPoliciesPanel } from '@/components/auth-network/network-policies/NetworkPoliciesPanel'

const deleteMutate = vi.fn()

vi.mock('@/hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))

vi.mock('@/hooks/useAuthNetwork', () => ({
  useNetworkPolicies: () => ({
    data: [
      {
        policy_id: 'NP_1',
        policy_name: 'Office IP Range',
        policy_type: 'network',
        description: 'Office network',
        is_enabled: true,
        ip_whitelist_entries: ['10.0.0.0/16'],
        vpc_rules: [],
        scope: 'ACCOUNT',
        bound_entities: [],
        blocked_ip_list: ['1.2.3.4/32'],
        expiration_date: null,
      },
    ],
    isLoading: false,
    error: null,
  }),
  useCreateNetworkPolicy: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false }),
  useDeleteNetworkPolicy: () => ({ mutate: deleteMutate, isPending: false }),
}))

describe('NetworkPoliciesPanel', () => {
  it('renders real network policy data', () => {
    render(<NetworkPoliciesPanel />)
    expect(screen.getByText('Office IP Range')).toBeInTheDocument()
    expect(screen.getByText('ACCOUNT')).toBeInTheDocument()
  })

  it('triggers deletion of a policy', () => {
    render(<NetworkPoliciesPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Delete/i }))
    expect(deleteMutate).toHaveBeenCalledWith('NP_1')
  })
})

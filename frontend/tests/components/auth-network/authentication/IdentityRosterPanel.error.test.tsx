import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { IdentityRosterPanel } from '@/components/auth-network/authentication/IdentityRosterPanel'

vi.mock('@/hooks/useAuthNetwork', () => ({
  useIdentities: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useRemediateIdentity: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
}))

describe('IdentityRosterPanel error state', () => {
  it('renders an error message when the identity roster fails to load', () => {
    render(<IdentityRosterPanel />)
    expect(screen.getByText(/Failed to fetch the identity roster/i)).toBeInTheDocument()
  })
})

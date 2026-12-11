import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { IdentityRosterPanel } from '@/components/auth-network/authentication/IdentityRosterPanel'

const remediateMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useIdentities: () => ({
    data: [
      {
        user_name: 'JDOE',
        user_type: 'PERSON',
        auth_method: 'SAML',
        sso_enforced: true,
        mfa_enrolled: false,
        has_admin_privileges: true,
        drift_flag: 'MFA_NOT_ENROLLED',
      },
    ],
    isLoading: false,
    error: null,
  }),
  useRemediateIdentity: () => ({ mutate: remediateMutate, isPending: false, variables: undefined }),
}))

describe('IdentityRosterPanel', () => {
  it('renders the live identity roster', () => {
    render(<IdentityRosterPanel />)
    expect(screen.getByText('JDOE')).toBeInTheDocument()
    expect(screen.getByText('MFA_NOT_ENROLLED')).toBeInTheDocument()
  })

  it('triggers drift remediation for a flagged identity', () => {
    render(<IdentityRosterPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Remediate/i }))
    expect(remediateMutate).toHaveBeenCalledWith({ userName: 'JDOE', request: { action: 'REMEDIATE_DRIFT' } })
  })
})

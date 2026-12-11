import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AuthPoliciesPanel } from '@/components/auth-network/auth-policies/AuthPoliciesPanel'

const deleteMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useAuthPolicies: () => ({
    data: [
      {
        policy_id: 'AP_1',
        policy_name: 'Corporate MFA',
        description: 'Requires MFA for all users',
        requires_mfa: true,
        requires_sso: true,
        ip_restricted: false,
        allowed_auth_methods: ['SAML'],
        is_enabled: true,
        enforcement_mode: 'STRICT',
        client_types_allowed: ['SNOWFLAKE_UI'],
        attached_user_count: 42,
      },
    ],
    isLoading: false,
    error: null,
  }),
  useCreateAuthPolicy: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false }),
  useDeleteAuthPolicy: () => ({ mutate: deleteMutate, isPending: false }),
}))

describe('AuthPoliciesPanel', () => {
  it('renders real authentication policy data', () => {
    render(<AuthPoliciesPanel />)
    expect(screen.getByText('Corporate MFA')).toBeInTheDocument()
    expect(screen.getByText('MFA Required')).toBeInTheDocument()
    expect(screen.getByText('42')).toBeInTheDocument()
  })

  it('triggers deletion of a policy', () => {
    render(<AuthPoliciesPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Delete/i }))
    expect(deleteMutate).toHaveBeenCalledWith('AP_1')
  })
})

import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ServicePrincipalsPanel } from '@/components/auth-network/service-principals/ServicePrincipalsPanel'

const registerMutate = vi.fn()
const rotateMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useServicePrincipals: () => ({
    data: [
      {
        service_account_id: 'S_PROD_DEPLOY',
        owner_email: 'owner@example.com',
        auth_type: 'KEY_PAIR',
        key_age_days: 120,
        rotation_status: 'OVERDUE',
        has_secondary_key: false,
      },
    ],
    isLoading: false,
    error: null,
  }),
  useRegisterServicePrincipal: () => ({ mutate: registerMutate, isPending: false, isError: false }),
  useRotateKeyPair: () => ({ mutate: rotateMutate, isPending: false, isSuccess: false, isError: false }),
}))

describe('ServicePrincipalsPanel', () => {
  it('renders the service principal registry', () => {
    render(<ServicePrincipalsPanel />)
    expect(screen.getByText('S_PROD_DEPLOY')).toBeInTheDocument()
    expect(screen.getByText('OVERDUE')).toBeInTheDocument()
  })

  it('opens rotation form and triggers key rotation', () => {
    render(<ServicePrincipalsPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Rotate Key/i }))
    fireEvent.change(screen.getByPlaceholderText(/BEGIN PUBLIC KEY/i), { target: { value: '-----BEGIN PUBLIC KEY-----abc' } })
    const rotateButtons = screen.getAllByRole('button', { name: 'Rotate Key' })
    fireEvent.click(rotateButtons[0])
    expect(rotateMutate).toHaveBeenCalledWith(
      {
        accountId: 'S_PROD_DEPLOY',
        request: { public_key_pem: '-----BEGIN PUBLIC KEY-----abc' },
      },
      expect.objectContaining({ onSuccess: expect.any(Function) }),
    )
  })
})

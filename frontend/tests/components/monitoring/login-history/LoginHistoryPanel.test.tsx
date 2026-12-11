import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { LoginHistoryPanel } from '@/components/monitoring/login-history/LoginHistoryPanel'

const blockMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useLoginAnomalies: () => ({
    data: {
      items: [
        {
          user_name: 'JDOE',
          client_ip: '203.0.113.5',
          auth_method: 'PASSWORD',
          error_code: 'INCORRECT_PASSWORD',
          error_message: 'Incorrect password',
          timestamp: '2026-01-01T00:00:00Z',
          brute_force_flag: true,
        },
      ],
      hasMore: false,
    },
    isLoading: false,
    isFetching: false,
    error: null,
  }),
  useBlockIp: () => ({ mutate: blockMutate, isPending: false, variables: undefined }),
}))

describe('LoginHistoryPanel', () => {
  it('renders live login anomalies', () => {
    render(<LoginHistoryPanel />)
    expect(screen.getByText('JDOE')).toBeInTheDocument()
    expect(screen.getByText('203.0.113.5')).toBeInTheDocument()
  })

  it('triggers IP blocking', () => {
    render(<LoginHistoryPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Block IP/i }))
    expect(blockMutate).toHaveBeenCalledWith('203.0.113.5')
  })
})

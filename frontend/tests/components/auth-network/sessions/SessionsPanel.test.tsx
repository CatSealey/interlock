import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { SessionsPanel } from '@/components/auth-network/sessions/SessionsPanel'

const killMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useSessions: () => ({
    data: [
      {
        session_id: 'SESS_1',
        user_name: 'JDOE',
        initial_ip: '10.0.0.1',
        current_ip: '203.0.113.9',
        session_age_hours: 3.5,
        anomaly_flag: 'IP_DRIFT',
      },
    ],
    isLoading: false,
    error: null,
  }),
  useKillSession: () => ({ mutate: killMutate, isPending: false, variables: undefined }),
}))

describe('SessionsPanel', () => {
  it('renders live session data with anomaly flags', () => {
    render(<SessionsPanel />)
    expect(screen.getByText('SESS_1')).toBeInTheDocument()
    expect(screen.getByText('IP_DRIFT')).toBeInTheDocument()
  })

  it('triggers session termination', () => {
    render(<SessionsPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Kill Session/i }))
    expect(killMutate).toHaveBeenCalledWith('SESS_1')
  })
})

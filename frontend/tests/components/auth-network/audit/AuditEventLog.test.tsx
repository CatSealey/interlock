import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AuditEventLog } from '@/components/auth-network/audit/AuditEventLog'

const exportMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useAuditEvents: () => ({
    data: [
      {
        audit_event_id: 'EVT_1',
        timestamp: '2026-01-01T00:00:00Z',
        category: 'AUTHENTICATION',
        event_name: 'LOGIN_SUCCESS',
        actor: 'JDOE',
        client_ip: '10.0.0.1',
        session_id: 'SESS_1',
        severity: 'INFO',
        details: {},
      },
    ],
    isLoading: false,
    error: null,
  }),
  useExportAudit: () => ({ mutate: exportMutate, isPending: false, isSuccess: false, isError: false, data: undefined }),
}))

describe('AuditEventLog', () => {
  it('renders the unified audit event stream', () => {
    render(<AuditEventLog />)
    expect(screen.getByText('LOGIN_SUCCESS')).toBeInTheDocument()
    expect(screen.getByText('JDOE')).toBeInTheDocument()
  })

  it('triggers export to SIEM', () => {
    render(<AuditEventLog />)
    fireEvent.click(screen.getByRole('button', { name: /Export to SIEM/i }))
    expect(exportMutate).toHaveBeenCalledWith({ destination: 'SPLUNK', hours: 24 })
  })
})

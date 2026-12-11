import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { RbacDriftPanel } from '@/components/monitoring/rbac-drift/RbacDriftPanel'

const runScanMutate = vi.fn()
const remediateMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useDriftFindings: () => ({
    data: [
      {
        finding_id: 'FIND_1',
        entity_type: 'ROLE',
        entity_name: 'ADMIN_ROLE',
        drift_type: 'UNAUTHORIZED_GRANT',
        detected_grant: 'GRANT ROLE ADMIN_ROLE TO USER JDOE',
        risk_severity: 'CRITICAL',
        remediation_ddl: 'REVOKE ROLE ADMIN_ROLE FROM USER JDOE',
        status: 'OPEN',
      },
    ],
    isLoading: false,
    error: null,
  }),
  useRunDriftScan: () => ({ mutate: runScanMutate, isPending: false }),
  useRemediateFinding: () => ({ mutate: remediateMutate, isPending: false }),
  useManualActivity: () => ({ data: { events: [] } }),
}))

describe('RbacDriftPanel', () => {
  it('renders live drift findings', () => {
    render(<RbacDriftPanel />)
    expect(screen.getByText('ADMIN_ROLE')).toBeInTheDocument()
    expect(screen.getByText('CRITICAL')).toBeInTheDocument()
  })

  it('triggers a drift scan', () => {
    render(<RbacDriftPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Run Scan Now/i }))
    expect(runScanMutate).toHaveBeenCalled()
  })

  it('triggers remediation for an open finding', () => {
    render(<RbacDriftPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Remediate/i }))
    expect(remediateMutate).toHaveBeenCalledWith({
      findingId: 'FIND_1',
      request: { acknowledge_as_baseline: false },
    })
  })
})

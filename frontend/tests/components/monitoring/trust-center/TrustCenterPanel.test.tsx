import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TrustCenterPanel } from '@/components/monitoring/trust-center/TrustCenterPanel'

const approveMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useTrustFindings: () => ({
    data: {
      items: [
        {
          finding_id: 'TF_1',
          scanner_package: 'CIS_BENCHMARK',
          rule_id: 'CIS-1.1',
          description: 'MFA not enforced',
          severity: 'HIGH',
          status: 'OPEN',
          remediation_ddl: 'ALTER USER ... SET MFA',
        },
      ],
      hasMore: false,
    },
    isLoading: false,
    isFetching: false,
    error: null,
  }),
  useTrustScore: () => ({ data: { score: 88 } }),
  useApproveTrustException: () => ({ mutate: approveMutate, isPending: false, variables: undefined, isError: false }),
}))

describe('TrustCenterPanel', () => {
  it('renders live findings and posture score', () => {
    render(<TrustCenterPanel />)
    expect(screen.getByText('CIS-1.1')).toBeInTheDocument()
    expect(screen.getByText(/Score: 88/i)).toBeInTheDocument()
  })

  it('triggers remediation', () => {
    render(<TrustCenterPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Remediate/i }))
    expect(approveMutate).toHaveBeenCalledWith({
      findingId: 'TF_1',
      request: { apply_remediation_instead: true },
    })
  })
})

import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { CompliancePosturePanel } from '@/components/auth-network/compliance/CompliancePosturePanel'

const generateMutate = vi.fn()

vi.mock('@/hooks/useAuthNetwork', () => ({
  useCompliancePosture: () => ({
    data: [
      {
        event_id: 'DRIFT_1',
        timestamp: '2026-01-01T00:00:00Z',
        event_type: 'NETWORK_POLICY_WEAKENED',
        severity: 'HIGH',
        affected_object: 'NETWORK_POLICY_1',
        compliance_framework_impact: ['SOC2'],
        remediation_ddl: null,
      },
    ],
    isLoading: false,
    error: null,
  }),
  useGenerateEvidencePack: () => ({
    mutate: generateMutate,
    isPending: false,
    isSuccess: false,
    isError: false,
    data: undefined,
  }),
}))

describe('CompliancePosturePanel', () => {
  it('renders live drift findings', () => {
    render(<CompliancePosturePanel />)
    expect(screen.getByText('NETWORK POLICY WEAKENED')).toBeInTheDocument()
    expect(screen.getByText('Affected: NETWORK_POLICY_1')).toBeInTheDocument()
  })

  it('triggers evidence pack generation', () => {
    render(<CompliancePosturePanel />)
    fireEvent.click(screen.getByRole('button', { name: /Generate Evidence Pack/i }))
    expect(generateMutate).toHaveBeenCalledWith({ framework: 'SOC2' })
  })
})

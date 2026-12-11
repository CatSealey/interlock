import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import HealthChecks from '@/pages/HealthChecks'

const dormancyMutate = vi.fn()
const idle = (mutate = vi.fn()) => ({ mutate, isPending: false, error: null, data: undefined })

vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useHealthChecks', () => ({
  useScanDormancy: () => idle(dormancyMutate),
  useScanPrivilege: () => idle(),
  useScanFutureGrants: () => idle(),
  useScanNetwork: () => idle(),
  useScanResource: () => idle(),
  useHealthOverview: () => ({ data: undefined, isLoading: true, error: null }),
}))

describe('HealthChecks page', () => {
  it('renders all tabs', () => {
    render(<HealthChecks />)
    for (const t of ['Dormancy Sweeper', 'Privilege Footprint', 'Future Grants',
      'Network Perimeter', 'Resource Auditor', 'Health Dashboard']) {
      expect(screen.getByText(t)).toBeInTheDocument()
    }
  })

  it('runs a dormancy scan with the configured threshold', () => {
    render(<HealthChecks />)
    fireEvent.change(screen.getByLabelText(/Inactivity Threshold/), { target: { value: '60' } })
    fireEvent.click(screen.getByText('Scan Inactive Identities'))
    expect(dormancyMutate).toHaveBeenCalledWith({
      inactive_days_threshold: 60, dormant_days_threshold: 180,
    })
  })

  it('switches to the dashboard tab', () => {
    render(<HealthChecks />)
    fireEvent.click(screen.getByText('Health Dashboard'))
    expect(screen.getByText(/Loading health status/)).toBeInTheDocument()
  })
})

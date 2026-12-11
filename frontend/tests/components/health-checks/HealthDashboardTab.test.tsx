import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { HealthDashboardTab } from '@/components/health-checks/HealthDashboardTab'

const hook = vi.fn()
vi.mock('@/hooks/useHealthChecks', () => ({ useHealthOverview: () => hook() }))

describe('HealthDashboardTab', () => {
  it('loading', () => {
    hook.mockReturnValue({ data: undefined, isLoading: true, error: null })
    render(<HealthDashboardTab />)
    expect(screen.getByText(/Loading health status/)).toBeInTheDocument()
  })

  it('error', () => {
    hook.mockReturnValue({ data: undefined, isLoading: false, error: new Error('x') })
    render(<HealthDashboardTab />)
    expect(screen.getByRole('alert')).toBeInTheDocument()
  })

  it('empty (no scans)', () => {
    hook.mockReturnValue({
      data: { has_scans: false, status: 'unknown', overall_score: 0, dormancy_issues: 0,
        privilege_issues: 0, network_issues: 0, recommendations: ['Create scans'] },
      isLoading: false, error: null,
    })
    render(<HealthDashboardTab />)
    expect(screen.getByText('No health scans configured')).toBeInTheDocument()
  })

  it('data', () => {
    hook.mockReturnValue({
      data: { has_scans: true, status: 'healthy', overall_score: 91, dormancy_issues: 2,
        privilege_issues: 0, network_issues: 1, recommendations: ['Keep going'] },
      isLoading: false, error: null,
    })
    render(<HealthDashboardTab />)
    expect(screen.getByText('91%')).toBeInTheDocument()
    expect(screen.getByText('HEALTHY')).toBeInTheDocument()
    expect(screen.getByText('Keep going')).toBeInTheDocument()
  })
})

import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { DashboardPanel } from '@/components/monitoring/dashboard/DashboardPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useDashboardSummary: () => ({
    data: {
      overall_health_pct: 92.5,
      rbac_drift_open_findings: 3,
      task_success_count: 40,
      task_failure_count: 2,
      ingestion_running_count: 5,
      ingestion_error_count: 1,
      login_success_rate_pct: 99.1,
      trust_center_score: 87,
      active_notification_channels: 4,
      monthly_credit_cap: 100,
      current_credit_usage: 42,
    },
    isLoading: false,
    error: null,
  }),
}))

describe('DashboardPanel', () => {
  it('renders every pillar summary tile', () => {
    render(<DashboardPanel />)
    expect(screen.getByText('92.5%')).toBeInTheDocument()
    expect(screen.getByText('3')).toBeInTheDocument()
    expect(screen.getByText('40/2')).toBeInTheDocument()
    expect(screen.getByText('5/1')).toBeInTheDocument()
    expect(screen.getByText('99.1%')).toBeInTheDocument()
    expect(screen.getByText('87')).toBeInTheDocument()
    expect(screen.getByText('4')).toBeInTheDocument()
    expect(screen.getByText('42 / 100')).toBeInTheDocument()
  })
})

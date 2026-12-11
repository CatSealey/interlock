import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import Monitoring from '@/pages/Monitoring'

// A smoke test: catches the page failing to render at all (e.g. a broken
// import among its nine tab components). Behavior within a given tab is
// covered by that tab's own component-level tests under
// frontend/tests/components/monitoring/.
vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useMonitoring', () => ({
  useDriftFindings: () => ({ data: [], isLoading: false, error: null }),
  useRunDriftScan: () => ({ mutate: vi.fn(), isPending: false }),
  useRemediateFinding: () => ({ mutate: vi.fn(), isPending: false }),
  useManualActivity: () => ({ data: { events: [] } }),
  usePeriodicReview: () => ({ data: undefined, isLoading: false, error: null }),
  useTasks: () => ({ data: { items: [], hasMore: false }, isLoading: false, error: null }),
  useTaskDag: () => ({ data: undefined, isLoading: false }),
  useResumeTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useSuspendTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useExecuteTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useAlerts: () => ({ data: { items: [], hasMore: false }, isLoading: false, error: null }),
  useResumeAlert: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useSuspendAlert: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useModifyAlertCondition: () => ({ mutate: vi.fn(), isPending: false }),
  useTestAlertCondition: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false, data: undefined }),
  usePipes: () => ({ data: { items: [], hasMore: false }, isLoading: false, error: null }),
  useRefreshPipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  usePausePipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useResumePipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useTrustFindings: () => ({ data: { items: [], hasMore: false }, isLoading: false, error: null }),
  useTrustScore: () => ({ data: undefined }),
  useApproveTrustException: () => ({ mutate: vi.fn(), isPending: false, variables: undefined, isError: false }),
  useAccessEvents: () => ({ data: { items: [], hasMore: false }, isLoading: false, error: null }),
  useExfiltrationFlags: () => ({ data: [] }),
  useLineage: () => ({ data: undefined, isLoading: false }),
  useLoginAnomalies: () => ({ data: { items: [], hasMore: false }, isLoading: false, error: null }),
  useBlockIp: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useNotificationChannels: () => ({ data: [], isLoading: false, error: null }),
  useCreateNotificationChannel: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
  useTestNotificationChannel: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useDeliveryLog: () => ({ data: [], isLoading: false }),
  useMonitoringConfig: () => ({ data: undefined, isLoading: false, error: null }),
  useUpdateMonitoringConfig: () => ({ mutate: vi.fn(), isPending: false, isError: false, isSuccess: false }),
  useDashboardSummary: () => ({ data: undefined, isLoading: false, error: null }),
}))

describe('Monitoring page', () => {
  it('renders the tab shell with no crash', () => {
    render(<Monitoring />)
    expect(screen.getByText('Monitoring & Observability')).toBeInTheDocument()
    expect(screen.getByText('Dashboard')).toBeInTheDocument()
    expect(screen.getByText('RBAC Drift')).toBeInTheDocument()
    expect(screen.getByText('Task Monitoring')).toBeInTheDocument()
    expect(screen.getByText('Config & Dashboard')).toBeInTheDocument()
  })
})

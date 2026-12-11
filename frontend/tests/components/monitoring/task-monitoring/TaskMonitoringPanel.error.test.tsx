import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TaskMonitoringPanel } from '@/components/monitoring/task-monitoring/TaskMonitoringPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useTasks: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useResumeTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useSuspendTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useExecuteTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useTaskDag: () => ({ data: undefined, isLoading: false }),
}))

describe('TaskMonitoringPanel error state', () => {
  it('renders an error message when the task fleet fails to load', () => {
    render(<TaskMonitoringPanel />)
    expect(screen.getByText(/Failed to fetch the task fleet/i)).toBeInTheDocument()
  })
})

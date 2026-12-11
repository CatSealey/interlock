import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TaskMonitoringPanel } from '@/components/monitoring/task-monitoring/TaskMonitoringPanel'

const executeMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  useTasks: () => ({
    data: {
      items: [
        {
          task_name: 'DRIFT_DETECTION_ENGINE',
          state: 'FAILED',
          error_code: 'E001',
          error_message: 'Timeout',
          duration_seconds: 120,
          child_tasks_affected: ['CHILD_1'],
        },
        {
          task_name: 'DAG_CHILD',
          state: 'FAILED_AND_AUTO_SUSPENDED',
          error_code: 'E002',
          error_message: 'Division by zero',
          duration_seconds: 1,
          child_tasks_affected: [],
        },
        {
          task_name: 'HEALTHY_TASK',
          state: 'SUCCEEDED',
          error_code: null,
          error_message: null,
          duration_seconds: 5,
          child_tasks_affected: [],
        },
      ],
      hasMore: false,
    },
    isLoading: false,
    isFetching: false,
    error: null,
  }),
  useResumeTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useSuspendTask: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useExecuteTask: () => ({ mutate: executeMutate, isPending: false, variables: undefined }),
  useTaskDag: () => ({ data: undefined, isLoading: false }),
}))

describe('TaskMonitoringPanel', () => {
  it('renders the task fleet', () => {
    render(<TaskMonitoringPanel />)
    expect(screen.getByText('DRIFT_DETECTION_ENGINE')).toBeInTheDocument()
    expect(screen.getByText('FAILED')).toBeInTheDocument()
  })

  it('triggers task execution', () => {
    render(<TaskMonitoringPanel />)
    fireEvent.click(screen.getAllByRole('button', { name: /Execute/i })[0])
    expect(executeMutate).toHaveBeenCalledWith('DRIFT_DETECTION_ENGINE')
  })

  it('counts non-exact failure states (e.g. FAILED_AND_AUTO_SUSPENDED) as failed', () => {
    render(<TaskMonitoringPanel />)
    expect(screen.getByText('Tasks (page 1)').nextSibling?.textContent).toBe('3')
    expect(screen.getByText('Succeeded').nextSibling?.textContent).toBe('1')
    expect(screen.getByText('Failed').nextSibling?.textContent).toBe('2')
    expect(screen.getByText('FAILED_AND_AUTO_SUSPENDED')).toBeInTheDocument()
  })
})

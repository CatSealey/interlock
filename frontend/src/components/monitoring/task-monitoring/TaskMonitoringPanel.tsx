import { useState } from 'react'
import { Play, CheckCircle2, Activity, AlertTriangle, GitBranch } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { useTasks, useResumeTask, useSuspendTask, useExecuteTask, useTaskDag } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import { Pagination } from '../shared/Pagination'
import type { TaskExecutionDTO } from '@/types/monitoring'

type TaskStateCategory = 'SUCCEEDED' | 'FAILED' | 'RUNNING' | 'OTHER'

const STATE_ICONS: Record<TaskStateCategory, JSX.Element | null> = {
  SUCCEEDED: <CheckCircle2 size={16} className="text-emerald-600" />,
  RUNNING: <Activity size={16} className="text-blue-600" />,
  FAILED: <AlertTriangle size={16} className="text-rose-600" />,
  OTHER: null,
}

/**
 * Classify a raw Snowflake TASK_HISTORY.STATE value into a display bucket.
 * Snowflake's real state vocabulary includes more than the 3 "happy path"
 * values (e.g. FAILED_AND_AUTO_SUSPENDED, CANCELLED, SKIPPED) -- matching
 * only exact "FAILED"/"SUCCEEDED"/"RUNNING" silently drops those into no
 * bucket at all, so totals stop reconciling.
 */
function classifyTaskState(state: string): TaskStateCategory {
  const upper = state.toUpperCase()
  if (upper.includes('FAIL') || upper === 'CANCELLED') return 'FAILED'
  if (upper === 'SUCCEEDED') return 'SUCCEEDED'
  if (upper === 'EXECUTING' || upper === 'RUNNING' || upper === 'SCHEDULED') return 'RUNNING'
  return 'OTHER'
}

export function TaskMonitoringPanel() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isFetching, error } = useTasks(undefined, page)
  const tasks = data?.items ?? []
  const resumeTask = useResumeTask()
  const suspendTask = useSuspendTask()
  const executeTask = useExecuteTask()
  const [selectedTask, setSelectedTask] = useState<string | null>(null)
  const { data: dag, isLoading: dagLoading } = useTaskDag(selectedTask)

  const succeeded = tasks.filter((task) => classifyTaskState(task.state) === 'SUCCEEDED').length
  const failed = tasks.filter((task) => classifyTaskState(task.state) === 'FAILED').length
  const running = tasks.filter((task) => classifyTaskState(task.state) === 'RUNNING').length
  const other = tasks.filter((task) => classifyTaskState(task.state) === 'OTHER').length

  const columns = [
    {
      header: 'Task',
      accessorKey: 'task_name',
      render: (value: string, item: TaskExecutionDTO) => (
        <button
          className="font-bold text-slate-900 dark:text-white hover:text-primary-600 text-left"
          onClick={() => setSelectedTask(value)}
        >
          {value}
          {item.child_tasks_affected.length > 0 && (
            <span className="ml-2 text-[10px] text-gray-400">({item.child_tasks_affected.length} children)</span>
          )}
          {item.credit_spike_flag && (
            <span className="ml-2 text-[10px] font-bold text-amber-600 uppercase">Credit spike</span>
          )}
        </button>
      ),
    },
    {
      header: 'State',
      accessorKey: 'state',
      render: (value: string) => (
        <span className="flex items-center gap-1 text-xs font-bold uppercase">
          {STATE_ICONS[classifyTaskState(value)]}
          {value}
        </span>
      ),
    },
    { header: 'Duration (s)', accessorKey: 'duration_seconds' },
    { header: 'Error', accessorKey: 'error_message', className: 'text-xs text-rose-500' },
    {
      header: 'Actions',
      accessorKey: 'task_name',
      render: (value: string) => (
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            isLoading={resumeTask.isPending && resumeTask.variables === value}
            onClick={() => resumeTask.mutate(value)}
          >
            Resume
          </Button>
          <Button
            variant="outline"
            size="sm"
            isLoading={suspendTask.isPending && suspendTask.variables === value}
            onClick={() => suspendTask.mutate(value)}
          >
            Suspend
          </Button>
          <Button
            variant="primary"
            size="sm"
            icon={<Play size={14} />}
            isLoading={executeTask.isPending && executeTask.variables === value}
            onClick={() => executeTask.mutate(value)}
          >
            Execute
          </Button>
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <StandardCard title="Task Monitoring" subtitle="Status and performance of scheduled tasks" icon={<Play size={20} />} noPadding>
        <div className={`grid grid-cols-1 gap-4 p-6 ${other > 0 ? 'md:grid-cols-5' : 'md:grid-cols-4'}`}>
          <div className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
            <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
              Tasks (page {page})
            </p>
            <p className="text-xl font-bold dark:text-white">{tasks.length}</p>
          </div>
          <div className="p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-xl border border-emerald-100 dark:border-emerald-900/30">
            <p className="text-[10px] font-bold text-emerald-600 uppercase tracking-widest mb-1">Succeeded</p>
            <p className="text-xl font-bold text-emerald-700 dark:text-emerald-500">{succeeded}</p>
          </div>
          <div className="p-4 bg-rose-50 dark:bg-rose-900/20 rounded-xl border border-rose-100 dark:border-rose-900/30">
            <p className="text-[10px] font-bold text-rose-600 uppercase tracking-widest mb-1">Failed</p>
            <p className="text-xl font-bold text-rose-700 dark:text-rose-500">{failed}</p>
          </div>
          <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-900/30">
            <p className="text-[10px] font-bold text-blue-600 uppercase tracking-widest mb-1">Running</p>
            <p className="text-xl font-bold text-blue-700 dark:text-blue-500">{running}</p>
          </div>
          {other > 0 && (
            <div className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-100 dark:border-amber-900/30">
              <p className="text-[10px] font-bold text-amber-600 uppercase tracking-widest mb-1">Other</p>
              <p className="text-xl font-bold text-amber-700 dark:text-amber-500">{other}</p>
            </div>
          )}
        </div>

        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch the task fleet" />
        ) : (
          <>
            <Table data={tasks} columns={columns} keyExtractor={(item) => item.task_name} emptyMessage="No tasks found." />
            <Pagination
              page={page}
              hasMore={data?.hasMore ?? false}
              onPageChange={setPage}
              isFetching={isFetching}
            />
          </>
        )}
      </StandardCard>

      {selectedTask && (
        <StandardCard
          title={`DAG: ${selectedTask}`}
          subtitle="Parent/child cascade for this task"
          icon={<GitBranch size={20} />}
          extra={
            <Button variant="ghost" size="sm" onClick={() => setSelectedTask(null)}>
              Close
            </Button>
          }
        >
          {dagLoading ? (
            <LoadingState />
          ) : (
            <pre className="text-xs font-mono bg-gray-50 dark:bg-gray-900 p-4 rounded-xl overflow-x-auto border border-gray-100 dark:border-gray-800">
              {JSON.stringify(dag, null, 2)}
            </pre>
          )}
        </StandardCard>
      )}
    </div>
  )
}

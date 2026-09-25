import { useState } from 'react'
import { Bell, ShieldAlert } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import {
  useAlerts,
  useResumeAlert,
  useSuspendAlert,
  useModifyAlertCondition,
  useTestAlertCondition,
} from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import { Pagination } from '../shared/Pagination'
import type { AlertExecutionDTO } from '@/types/monitoring'

export function AlertMonitoringPanel() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isFetching, error } = useAlerts(undefined, page)
  const alerts = data?.items ?? []
  const resumeAlert = useResumeAlert()
  const suspendAlert = useSuspendAlert()
  const modifyCondition = useModifyAlertCondition()
  const testCondition = useTestAlertCondition()
  const [editingAlert, setEditingAlert] = useState<string | null>(null)
  const [conditionSql, setConditionSql] = useState('')

  const columns = [
    { header: 'Alert', accessorKey: 'alert_name', className: 'font-bold text-slate-900 dark:text-white' },
    { header: 'Schedule', accessorKey: 'schedule', className: 'font-mono text-xs' },
    {
      header: 'Condition',
      accessorKey: 'condition_result',
      render: (value: string) => (
        <span className={`text-xs font-bold uppercase ${value === 'TRUE' ? 'text-rose-600' : 'text-emerald-600'}`}>{value}</span>
      ),
    },
    { header: 'Action Result', accessorKey: 'action_result' },
    { header: 'Error', accessorKey: 'error_message', className: 'text-xs text-rose-500' },
    { header: 'Last Evaluated', accessorKey: 'last_evaluation_timestamp', className: 'text-xs text-gray-400' },
    {
      header: 'Actions',
      accessorKey: 'alert_name',
      render: (value: string) => (
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            isLoading={resumeAlert.isPending && resumeAlert.variables === value}
            onClick={() => resumeAlert.mutate(value)}
          >
            Resume
          </Button>
          <Button
            variant="outline"
            size="sm"
            isLoading={suspendAlert.isPending && suspendAlert.variables === value}
            onClick={() => suspendAlert.mutate(value)}
          >
            Suspend
          </Button>
          <Button variant="ghost" size="sm" onClick={() => setEditingAlert(value)}>
            Edit Condition
          </Button>
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <StandardCard title="Alert Monitoring" subtitle="Managed notifications for policy violations and anomalous activity" icon={<Bell size={20} />} noPadding>
        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch the alert fleet" />
        ) : (
          <>
            <Table data={alerts} columns={columns} keyExtractor={(item: AlertExecutionDTO) => item.alert_name} emptyMessage="No alerts found." />
            <Pagination
              page={page}
              hasMore={data?.hasMore ?? false}
              onPageChange={setPage}
              isFetching={isFetching}
            />
          </>
        )}
      </StandardCard>

      {editingAlert && (
        <StandardCard
          title={`Modify Condition: ${editingAlert}`}
          icon={<ShieldAlert size={20} />}
          extra={
            <Button variant="ghost" size="sm" onClick={() => setEditingAlert(null)}>
              Close
            </Button>
          }
        >
          <div className="space-y-4">
            <textarea
              value={conditionSql}
              onChange={(event) => setConditionSql(event.target.value)}
              placeholder="SELECT ... FROM ..."
              rows={4}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-mono dark:border-slate-600 dark:bg-slate-800"
            />
            <div className="flex gap-3">
              <Button
                variant="outline"
                isLoading={testCondition.isPending}
                onClick={() => testCondition.mutate({ alertName: editingAlert, request: { condition_sql: conditionSql } })}
              >
                Test Condition
              </Button>
              <Button
                variant="primary"
                isLoading={modifyCondition.isPending}
                onClick={() =>
                  modifyCondition.mutate(
                    { alertName: editingAlert, request: { condition_sql: conditionSql } },
                    { onSuccess: () => setEditingAlert(null) },
                  )
                }
              >
                Save Condition
              </Button>
            </div>
            {testCondition.isSuccess && (
              <pre className="text-xs font-mono bg-gray-50 dark:bg-gray-900 p-3 rounded-lg border border-gray-100 dark:border-gray-800">
                {JSON.stringify(testCondition.data, null, 2)}
              </pre>
            )}
            {testCondition.isError && <ErrorState message="Condition test failed" />}
          </div>
        </StandardCard>
      )}
    </div>
  )
}

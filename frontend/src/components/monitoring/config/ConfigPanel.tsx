import { useEffect, useState } from 'react'
import { Sliders } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useMonitoringConfig, useUpdateMonitoringConfig } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'

export function ConfigPanel() {
  const { data: config, isLoading, error } = useMonitoringConfig()
  const updateConfig = useUpdateMonitoringConfig()

  const [assignedWarehouse, setAssignedWarehouse] = useState('')
  const [monthlyCreditCap, setMonthlyCreditCap] = useState(0)
  const [logRetentionDays, setLogRetentionDays] = useState(365)
  const [schedulesText, setSchedulesText] = useState('{}')

  useEffect(() => {
    if (config) {
      setAssignedWarehouse(config.assigned_warehouse)
      setMonthlyCreditCap(config.monthly_credit_cap)
      setLogRetentionDays(config.log_retention_days)
      setSchedulesText(JSON.stringify(config.schedules, null, 2))
    }
  }, [config])

  const handleSave = () => {
    let schedules: Record<string, string> = {}
    try {
      schedules = JSON.parse(schedulesText)
    } catch {
      return
    }
    updateConfig.mutate({
      assigned_warehouse: assignedWarehouse,
      monthly_credit_cap: monthlyCreditCap,
      schedules,
      log_retention_days: logRetentionDays,
    })
  }

  return (
    <div className="space-y-6">
      <StandardCard
        title="Monitoring & Scan Settings"
        subtitle="Fine-tune warehouse assignment, credit cap, schedules, and retention"
        icon={<Sliders size={20} />}
      >
        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch monitoring configuration" />
        ) : (
          <div className="space-y-6 max-w-2xl">
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Assigned Warehouse</label>
              <input
                type="text"
                value={assignedWarehouse}
                onChange={(event) => setAssignedWarehouse(event.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Monthly Credit Cap</label>
              <input
                type="number"
                value={monthlyCreditCap}
                onChange={(event) => setMonthlyCreditCap(Number(event.target.value))}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Log Retention (Days)</label>
              <input
                type="number"
                value={logRetentionDays}
                onChange={(event) => setLogRetentionDays(Number(event.target.value))}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">
                Schedules (JSON)
              </label>
              <textarea
                value={schedulesText}
                onChange={(event) => setSchedulesText(event.target.value)}
                rows={6}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-mono dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <Button variant="primary" isLoading={updateConfig.isPending} onClick={handleSave}>
              Save Configuration
            </Button>
            {updateConfig.isError && <ErrorState message="Failed to save monitoring configuration" />}
            {updateConfig.isSuccess && (
              <p className="text-sm text-emerald-600 font-bold">Configuration saved.</p>
            )}
          </div>
        )}
      </StandardCard>
    </div>
  )
}

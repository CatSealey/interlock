import { useState } from 'react'
import { CheckCircle, Play } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { useIntegrationLogs, useIntegrationProviders, useRunProviderAction } from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import type { IntegrationActionResult } from '@/types/integrations'
import { Notice, StatusPill, errorMessage, formatTimestamp } from './shared'

export function TestingPanel() {
  const providers = useIntegrationProviders()
  const history = useIntegrationLogs({ action: 'TEST' })
  const run = useRunProviderAction()
  const [selected, setSelected] = useState('')
  const [result, setResult] = useState<IntegrationActionResult | null>(null)
  const list = providers.data ?? []
  const current = selected || list[0]?.provider || ''

  return (
    <StandardCard
      title="Integration Testing & Validation"
      subtitle="Connection checks and test history"
      icon={<CheckCircle size={20} />}
    >
      {providers.isLoading && <LoadingState />}
      {providers.error && <ErrorState message={errorMessage(providers.error)} />}
      {providers.data && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="space-y-4">
            <Select
              aria-label="Integration to test"
              value={current}
              onChange={(e) => { setSelected(e.target.value); setResult(null) }}
              options={list.map((p) => ({ label: p.label, value: p.provider }))}
            />
            <Button
              variant="primary" size="lg" className="w-full" icon={<Play size={16} />}
              isLoading={run.isPending} disabled={!current}
              onClick={() => run.mutate({ provider: current, action: 'test' }, { onSuccess: setResult })}
            >
              Test Connection
            </Button>
            {run.isError && <ErrorState message={errorMessage(run.error)} />}
            {result && (
              <Notice tone="warn">
                <strong>{result.status.replace('_', ' ')}</strong>: {result.message}
              </Notice>
            )}
          </div>
          <div>
            <h4 className="text-xs font-bold dark:text-white uppercase mb-4">Test History</h4>
            {history.isLoading && <LoadingState />}
            {history.error && <ErrorState message={errorMessage(history.error)} />}
            {history.data && history.data.length === 0 && (
              <EmptyState message="No connection tests have been recorded." />
            )}
            {history.data && history.data.length > 0 && (
              <table className="w-full text-left text-xs">
                <thead className="text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                  <tr><th className="py-2">Integration</th><th>When</th><th>Status</th></tr>
                </thead>
                <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                  {history.data.map((h) => (
                    <tr key={h.log_id}>
                      <td className="py-2 dark:text-white">{h.integration_name}</td>
                      <td className="dark:text-gray-300">{formatTimestamp(h.timestamp)}</td>
                      <td><StatusPill status={h.status} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}
    </StandardCard>
  )
}

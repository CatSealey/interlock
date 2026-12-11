import { Globe } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useIntegrationNetworkRules } from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import { Notice, StatusPill, errorMessage } from './shared'

export function NetworkRulesPanel() {
  const { data, isLoading, error } = useIntegrationNetworkRules()
  return (
    <StandardCard
      title="Network Rules"
      subtitle="Egress destinations implied by configured integrations"
      icon={<Globe size={20} />}
    >
      {isLoading && <LoadingState />}
      {error && <ErrorState message={errorMessage(error)} />}
      {data && (
        <div className="space-y-4">
          <Notice tone="warn">{data.note}</Notice>
          {data.rules.length === 0 ? (
            <EmptyState message="No integrations with network endpoints are configured." />
          ) : (
            <table className="w-full text-left text-xs">
              <thead className="text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                <tr><th className="py-2">Rule</th><th>Destination</th><th>Ports</th><th>Protocol</th><th>Status</th></tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {data.rules.map((r) => (
                  <tr key={r.rule_name}>
                    <td className="py-2 font-mono dark:text-white">{r.rule_name}</td>
                    <td className="dark:text-gray-300">{r.destination}</td>
                    <td className="dark:text-gray-300">{r.ports.join(', ')}</td>
                    <td className="dark:text-gray-300">{r.protocol}</td>
                    <td><StatusPill status={r.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </StandardCard>
  )
}

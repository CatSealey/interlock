import { Settings } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useIntegrationProviders } from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import type { IntegrationCategory } from '@/types/integrations'
import { StatusPill, errorMessage, formatTimestamp } from './shared'

const CATEGORY_LABELS: Record<IntegrationCategory, string> = {
  notifications: 'Notifications',
  data_tools: 'Data Tools',
  identity_providers: 'Identity Providers',
}

interface ConfigurationPanelProps {
  onConfigure: (category: IntegrationCategory) => void
}

/** Status dashboard of every integration; setup itself lives in each category tab. */
export function ConfigurationPanel({ onConfigure }: ConfigurationPanelProps) {
  const { data = [], isLoading, error } = useIntegrationProviders()
  const configured = data.filter((p) => p.configured).length

  return (
    <StandardCard
      title="Integration Status Dashboard"
      subtitle={`${configured} of ${data.length} integrations configured`}
      icon={<Settings size={20} />}
    >
      {isLoading && <LoadingState />}
      {error && <ErrorState message={errorMessage(error)} />}
      {!isLoading && !error && data.length === 0 && <EmptyState message="No integrations available." />}
      {data.length > 0 && (
        <table className="w-full text-left text-xs">
          <thead className="text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
            <tr><th className="py-2">Integration</th><th>Category</th><th>Status</th><th>Last saved</th><th /></tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {data.map((p) => (
              <tr key={p.provider}>
                <td className="py-3 font-bold dark:text-white">{p.label}</td>
                <td className="dark:text-gray-300">{CATEGORY_LABELS[p.category]}</td>
                <td><StatusPill status={p.status} /></td>
                <td className="dark:text-gray-300">{formatTimestamp(p.last_updated)}</td>
                <td className="text-right">
                  <Button variant="outline" size="sm" onClick={() => onConfigure(p.category)}>
                    {p.configured ? 'View' : 'Configure'}
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </StandardCard>
  )
}

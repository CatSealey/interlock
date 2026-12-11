import { useState } from 'react'
import { Building } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { useLoadSector, useSectors } from '@/hooks/useMigration'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import type { RoleMapping } from '@/types/migration'
import { errorMessage } from './errors'

export function SectorSpecificTab({ onLoad }: { onLoad: (m: RoleMapping[]) => void }) {
  const { data: sectors, isLoading, error } = useSectors()
  const load = useLoadSector()
  const [selected, setSelected] = useState<string>('')
  const [loaded, setLoaded] = useState<string | null>(null)
  const current = sectors?.find((s) => s.id === (selected || sectors[0]?.id))

  return (
    <StandardCard title="Sector-Specific Migration" subtitle="Load industry RBAC blueprints into the migration plan" icon={<Building size={20} />}>
      {isLoading && <LoadingState />}
      {error && <ErrorState message={errorMessage(error, 'Failed to load sector blueprints')} />}
      {sectors && sectors.length === 0 && <EmptyState message="No sector blueprints are available." />}
      {sectors && current && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-1 space-y-6">
            <Select label="Target Industry Sector" value={current.id}
              options={sectors.map((s) => ({ label: s.label, value: s.id }))}
              onChange={(e) => { setSelected(e.target.value); setLoaded(null) }} />
            <div className="p-6 bg-blue-50 dark:bg-blue-900/20 rounded-2xl border border-blue-100 dark:border-blue-800/50">
              <h4 className="text-sm font-bold text-blue-900 dark:text-blue-400 mb-2">Sector Blueprint</h4>
              <p className="text-xs text-blue-700 dark:text-blue-500 leading-relaxed">{current.summary} ({current.role_count} roles)</p>
            </div>
            {load.error && <ErrorState message={errorMessage(load.error, 'Failed to load blueprint')} />}
            <Button variant="primary" className="w-full" isLoading={load.isPending}
              onClick={() => load.mutate(current.id, { onSuccess: (d) => { onLoad(d.mappings); setLoaded(d.label) } })}>
              Load Blueprint into Plan
            </Button>
            {loaded && <p className="text-xs text-emerald-600">{loaded} roles loaded. Review them in Plan &amp; Dry Run.</p>}
          </div>
          <div className="lg:col-span-2">
            <div className="bg-gray-50 dark:bg-gray-900 rounded-2xl p-6 border border-gray-100 dark:border-gray-800">
              <h4 className="text-xs font-bold text-gray-400 uppercase mb-1">Recommended Sector Guardrails</h4>
              <p className="text-[10px] text-amber-600 mb-4">
                Guardrails are recommendations only. This tool creates blueprint roles; it does not enforce these controls.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {current.guardrails.map((g) => (
                  <div key={g.title} className="p-4 bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
                    <p className="text-sm font-bold dark:text-white mb-1">{g.title}</p>
                    <p className="text-[10px] text-gray-500">{g.description}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </StandardCard>
  )
}

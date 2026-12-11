import { useState } from 'react'
import { Building, CheckCircle } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useSectors } from '@/hooks/useTemplates'
import { DataTable, DownloadControl } from './shared'
import { EXPORT_FORMATS, errorMessage } from './utils'

export function SectorGuidanceTab() {
  const sectors = useSectors()
  const [selected, setSelected] = useState<string | null>(null)

  if (sectors.isLoading) return <LoadingState />
  if (sectors.error || !sectors.data) {
    return <ErrorState message={errorMessage(sectors.error, 'Failed to load sector guidance')} />
  }
  const current = sectors.data.find((s) => s.id === selected) ?? sectors.data[0]

  return (
    <StandardCard
      title="Sector-Specific Guidance"
      subtitle="Reference guidance tailored to your industry"
      icon={<Building size={20} />}
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="space-y-6">
          <h4 className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">Select Industry</h4>
          <div className="grid grid-cols-2 gap-3">
            {sectors.data.map((s) => (
              <button
                key={s.id}
                onClick={() => setSelected(s.id)}
                aria-pressed={s.id === current.id}
                className={`p-4 border rounded-xl text-sm font-bold text-left transition-all ${
                  s.id === current.id
                    ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20 text-primary-700'
                    : 'bg-gray-50 dark:bg-gray-900 border-gray-100 dark:border-gray-800 text-gray-600 dark:text-gray-300 hover:border-primary-500'
                }`}
              >
                {s.name}
              </button>
            ))}
          </div>
          <DownloadControl
            label="Generate sector RBAC guide"
            formats={EXPORT_FORMATS}
            target={(format) => ({ kind: 'sector', id: current.id, format })}
          />
        </div>
        <div className="p-6 bg-primary-50 dark:bg-primary-900/20 rounded-2xl border border-primary-100 dark:border-primary-800/50">
          <h4 className="font-bold dark:text-white mb-4 flex items-center gap-2">
            <CheckCircle size={18} className="text-primary-600" />
            Health Check Focus
          </h4>
          <ul className="space-y-3">
            {current.health_check_focus.map((item) => (
              <li key={item} className="flex gap-3 text-sm text-gray-600 dark:text-gray-400">
                <div className="w-1.5 h-1.5 bg-primary-500 rounded-full mt-1.5 shrink-0" />
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="mt-8 space-y-4">
        <h4 className="font-bold dark:text-white">{current.title}</h4>
        <p className="text-sm text-gray-500">{current.summary}</p>
        <p className="text-xs text-gray-400">Frameworks: {current.frameworks.join(', ')}</p>
        <ul className="list-disc pl-5 text-sm text-gray-600 dark:text-gray-400 space-y-1">
          {current.guidance.map((g) => (
            <li key={g}>{g}</li>
          ))}
        </ul>
        <DataTable columns={['Role', 'Purpose', 'Controls']}>
          {current.role_templates.map((r) => (
            <tr key={r.role}>
              <td className="px-4 py-3 font-bold dark:text-white">{r.role}</td>
              <td className="px-4 py-3">{r.purpose}</td>
              <td className="px-4 py-3">{r.controls}</td>
            </tr>
          ))}
        </DataTable>
      </div>
    </StandardCard>
  )
}

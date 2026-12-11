import { GraduationCap } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useTraining } from '@/hooks/useTemplates'
import { DataTable, DownloadControl, NotImplementedNote } from './shared'
import { EXPORT_FORMATS, errorMessage } from './utils'

export function TrainingTab() {
  const training = useTraining()
  if (training.isLoading) return <LoadingState />
  if (training.error || !training.data) {
    return <ErrorState message={errorMessage(training.error, 'Failed to load training materials')} />
  }
  const { onboarding, scenarios, unavailable } = training.data
  return (
    <div className="space-y-8">
      <StandardCard
        title="Governance Administrator Onboarding"
        subtitle="Four-week onboarding plan"
        icon={<GraduationCap size={20} />}
      >
        <DataTable columns={['Phase', 'Task', 'Material', 'Duration']}>
          {onboarding.map((t) => (
            <tr key={`${t.phase}-${t.task}`}>
              <td className="px-4 py-3 font-bold dark:text-white">{t.phase}</td>
              <td className="px-4 py-3">{t.task}</td>
              <td className="px-4 py-3">
                {t.guide_id ? (
                  <DownloadControl label={t.material} formats={EXPORT_FORMATS}
                    target={(format) => ({ kind: 'guide', id: t.guide_id, format })} />
                ) : (
                  t.material
                )}
              </td>
              <td className="px-4 py-3">{t.duration}</td>
            </tr>
          ))}
        </DataTable>
      </StandardCard>

      <StandardCard title="Hands-on scenarios" subtitle="Practice exercises" icon={<GraduationCap size={20} />}>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {scenarios.map((s) => (
            <div key={s.id} className="p-4 border border-gray-100 dark:border-gray-800 rounded-xl">
              <h4 className="font-bold dark:text-white text-sm mb-2">{s.title}</h4>
              <ol className="list-decimal pl-4 text-xs text-gray-600 dark:text-gray-400 space-y-1">
                {s.steps.map((step) => <li key={step}>{step}</li>)}
              </ol>
              <p className="text-xs mt-2 font-bold dark:text-gray-300">Expected: {s.expected}</p>
            </div>
          ))}
        </div>
        <div className="mt-4 space-y-2">
          {unavailable.map((u) => <NotImplementedNote key={u}>{u}</NotImplementedNote>)}
        </div>
      </StandardCard>
    </div>
  )
}

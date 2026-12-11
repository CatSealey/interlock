import { useState } from 'react'
import { GraduationCap, Search } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useBestPractices, useGuide } from '@/hooks/useTemplates'
import { DownloadControl, NotImplementedNote, Pre } from './shared'
import { EXPORT_FORMATS, errorMessage, inputClass } from './utils'

const TYPES = ['RBAC Patterns', 'RLS Examples', 'SoD Matrices']

export function BestPracticesTab() {
  const [search, setSearch] = useState('')
  const [types, setTypes] = useState<string[]>([])
  const [viewing, setViewing] = useState<string | null>(null)
  const docs = useBestPractices({ search: search || undefined, doc_type: types.length ? types : undefined })
  const guide = useGuide(viewing)

  const toggle = (t: string) => setTypes((cur) => (cur.includes(t) ? cur.filter((x) => x !== t) : [...cur, t]))

  return (
    <StandardCard
      title="Best Practices Library"
      subtitle="Searchable governance documentation"
      icon={<GraduationCap size={20} />}
    >
      <div className="space-y-6">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
          <input
            aria-label="Search documentation"
            className={`${inputClass} pl-10`}
            placeholder="e.g. 'role hierarchy', 'RLS predicate'..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <div className="flex flex-wrap gap-2">
          {TYPES.map((t) => (
            <button
              key={t}
              aria-pressed={types.includes(t)}
              onClick={() => toggle(t)}
              className={`px-3 py-1 rounded-full text-xs font-bold border ${
                types.includes(t) ? 'bg-primary-600 text-white border-primary-600' : 'border-gray-200 text-gray-500'
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {docs.isLoading && <LoadingState />}
        {docs.error && <ErrorState message={errorMessage(docs.error, 'Failed to load documentation')} />}
        {docs.data && docs.data.length === 0 && <EmptyState message="No documents match your filters." />}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {docs.data?.map((d) => (
            <div key={d.id} className="p-4 border border-gray-100 dark:border-gray-800 rounded-xl space-y-3">
              <div>
                <p className="font-bold dark:text-white text-sm">{d.title}</p>
                <p className="text-[10px] text-gray-500 uppercase tracking-widest">{d.type} · {d.sector}</p>
              </div>
              <div className="flex items-end gap-3">
                <Button variant="secondary" size="sm" onClick={() => setViewing(viewing === d.id ? null : d.id)}>
                  {viewing === d.id ? 'Hide' : 'View'}
                </Button>
                <DownloadControl label="Download" formats={EXPORT_FORMATS}
                  target={(format) => ({ kind: 'guide', id: d.id, format })} />
              </div>
            </div>
          ))}
        </div>
        {viewing && (
          <>
            {guide.isLoading && <LoadingState />}
            {guide.error && <ErrorState message={errorMessage(guide.error, 'Failed to load document')} />}
            {guide.data && <Pre>{guide.data.content}</Pre>}
          </>
        )}
        <NotImplementedNote>
          FAQ, glossary and pitfalls documents are not yet authored; view counts and PDF export are not yet implemented.
        </NotImplementedNote>
      </div>
    </StandardCard>
  )
}

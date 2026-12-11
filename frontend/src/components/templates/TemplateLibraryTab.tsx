import { useState } from 'react'
import { BookOpen, FileText, Trash2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import {
  useCreateTemplate,
  useDeleteTemplate,
  useGuide,
  useTemplateLibrary,
} from '@/hooks/useTemplates'
import { DownloadControl, NotImplementedNote, Pre } from './shared'
import { EXPORT_FORMATS, errorMessage, inputClass, labelClass } from './utils'

const CATEGORIES = ['GOVERNANCE', 'SECURITY', 'COMPLIANCE', 'OPERATIONS', 'TRAINING']

export function TemplateLibraryTab() {
  const library = useTemplateLibrary()
  const createTemplate = useCreateTemplate()
  const deleteTemplate = useDeleteTemplate()
  const [viewing, setViewing] = useState<string | null>(null)
  const guide = useGuide(viewing)
  const [name, setName] = useState('')
  const [category, setCategory] = useState('GOVERNANCE')
  const [seedGuide, setSeedGuide] = useState('')

  if (library.isLoading) return <LoadingState />
  if (library.error || !library.data) {
    return <ErrorState message={errorMessage(library.error, 'Failed to load the template library')} />
  }
  const { guides, templates, unavailable } = library.data
  const seed = guides.find((g) => g.id === seedGuide)

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {guides.map((g) => (
          <div
            key={g.id}
            className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-primary-500/50 transition-all"
          >
            <div className="flex justify-between items-start mb-4">
              <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                <FileText size={20} />
              </div>
              <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">{g.type}</span>
            </div>
            <h4 className="font-bold text-lg dark:text-white mb-2">{g.title}</h4>
            <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">{g.description}</p>
            <ul className="text-xs text-gray-500 mb-4 list-disc pl-4">
              {g.toc.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
            <Button
              variant="secondary"
              className="w-full mb-3"
              onClick={() => setViewing(viewing === g.id ? null : g.id)}
            >
              {viewing === g.id ? 'Hide' : 'Preview'}
            </Button>
            <DownloadControl
              label="Download"
              formats={EXPORT_FORMATS}
              target={(format) => ({ kind: 'guide', id: g.id, format })}
            />
          </div>
        ))}
      </div>

      {viewing && (
        <StandardCard title="Guide preview" icon={<BookOpen size={20} />}>
          {guide.isLoading && <LoadingState />}
          {guide.error && <ErrorState message={errorMessage(guide.error, 'Failed to load guide')} />}
          {guide.data && <Pre>{guide.data.content}</Pre>}
        </StandardCard>
      )}

      {unavailable.length > 0 && (
        <NotImplementedNote>
          Not yet available:{' '}
          {unavailable.map((u) => `${u.title} (${u.reason})`).join(' ')}
        </NotImplementedNote>
      )}

      <StandardCard
        title="Saved templates"
        subtitle="Templates saved to this workspace"
        icon={<FileText size={20} />}
      >
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6 items-end">
          <div>
            <label className={labelClass} htmlFor="tpl-name">Template name</label>
            <input id="tpl-name" className={inputClass} value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <Select
            label="Category" aria-label="Category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            options={CATEGORIES.map((c) => ({ label: c, value: c }))}
          />
          <Select
            label="Start from guide" aria-label="Start from guide"
            value={seedGuide}
            onChange={(e) => setSeedGuide(e.target.value)}
            options={[{ label: 'Select a guide', value: '' }, ...guides.map((g) => ({ label: g.title, value: g.id }))]}
          />
          <Button
            isLoading={createTemplate.isPending}
            disabled={!name.trim() || !seed}
            onClick={() =>
              seed &&
              createTemplate.mutate(
                {
                  template_name: name.trim(),
                  template_type: seed.template_type,
                  category,
                  from_guide_id: seed.id,
                },
                { onSuccess: () => setName('') },
              )
            }
          >
            Save template
          </Button>
        </div>
        {createTemplate.isError && (
          <ErrorState message={errorMessage(createTemplate.error, 'Failed to save template')} />
        )}
        {deleteTemplate.isError && (
          <ErrorState message={errorMessage(deleteTemplate.error, 'Failed to delete template')} />
        )}
        {templates.length === 0 ? (
          <EmptyState message="No templates saved yet. Pick a guide above to save one." />
        ) : (
          <ul className="divide-y divide-gray-50 dark:divide-gray-800">
            {templates.map((t) => (
              <li key={t.template_id} className="py-4 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="font-bold text-sm dark:text-white">{t.template_name}</p>
                  <p className="text-[10px] text-gray-500 uppercase tracking-widest">
                    {t.template_type} · {t.category} · v{t.version}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <DownloadControl
                    label="Export"
                    formats={EXPORT_FORMATS}
                    target={(format) => ({ kind: 'template', id: t.template_id, format })}
                  />
                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={`Delete ${t.template_name}`}
                    isLoading={deleteTemplate.isPending && deleteTemplate.variables === t.template_id}
                    onClick={() => deleteTemplate.mutate(t.template_id)}
                  >
                    <Trash2 size={16} />
                  </Button>
                </div>
              </li>
            ))}
          </ul>
        )}
        <div className="mt-4">
          <NotImplementedNote>PDF and Word (DOCX) export are not yet implemented.</NotImplementedNote>
        </div>
      </StandardCard>
    </div>
  )
}

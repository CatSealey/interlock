import { useState } from 'react'
import { CheckCircle } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Select } from '@/components/ui/Select'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useComplianceDocs } from '@/hooks/useTemplates'
import { DataTable, DownloadControl, NotImplementedNote } from './shared'
import { EXPORT_FORMATS, errorMessage } from './utils'

export function ComplianceDocsTab() {
  const compliance = useComplianceDocs()
  const [frameworkId, setFrameworkId] = useState('')

  if (compliance.isLoading) return <LoadingState />
  if (compliance.error || !compliance.data) {
    return <ErrorState message={errorMessage(compliance.error, 'Failed to load compliance documentation')} />
  }
  const { frameworks, documents, assessment_note: note, unavailable } = compliance.data
  const current = frameworks.find((f) => f.id === frameworkId) ?? frameworks[0]

  return (
    <div className="space-y-8">
      <StandardCard
        title="Compliance Documentation"
        subtitle="Control requirements and evidence checklists per framework"
        icon={<CheckCircle size={20} />}
      >
        <div className="space-y-6">
          <NotImplementedNote>{note}</NotImplementedNote>
          {current && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-end">
                <Select
                  label="Compliance framework" aria-label="Compliance framework"
                  value={current.id}
                  onChange={(e) => setFrameworkId(e.target.value)}
                  options={frameworks.map((f) => ({ label: f.name, value: f.id }))}
                />
                <DownloadControl
                  label="Download checklist"
                  formats={EXPORT_FORMATS}
                  target={(format) => ({ kind: 'compliance', id: current.id, format })}
                />
              </div>
              <DataTable columns={['Control', 'Title', 'Evidence to collect']}>
                {current.controls.map((c) => (
                  <tr key={c.ref}>
                    <td className="px-4 py-3 font-bold dark:text-white">{c.ref}</td>
                    <td className="px-4 py-3">{c.title}</td>
                    <td className="px-4 py-3">
                      <ul className="list-disc pl-4">
                        {c.evidence.map((e) => <li key={e}>{e}</li>)}
                      </ul>
                    </td>
                  </tr>
                ))}
              </DataTable>
            </>
          )}
          <NotImplementedNote>{unavailable.join(' ')}</NotImplementedNote>
        </div>
      </StandardCard>

      <StandardCard title="Recorded document exports" subtitle="Exports generated from saved templates" icon={<CheckCircle size={20} />}>
        {documents.length === 0 ? (
          <EmptyState message="No documents exported yet. Export a saved template from the Template Library." />
        ) : (
          <DataTable columns={['Document', 'Template', 'Format', 'Generated']}>
            {documents.map((d) => (
              <tr key={d.document_id}>
                <td className="px-4 py-3 font-mono text-xs">{d.document_id}</td>
                <td className="px-4 py-3 font-mono text-xs">{d.template_id}</td>
                <td className="px-4 py-3">{d.document_type}</td>
                <td className="px-4 py-3">{d.generated_at ? new Date(d.generated_at).toLocaleString() : '-'}</td>
              </tr>
            ))}
          </DataTable>
        )}
      </StandardCard>
    </div>
  )
}

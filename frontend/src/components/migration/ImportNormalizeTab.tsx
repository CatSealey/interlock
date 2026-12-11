import { useRef, useState } from 'react'
import { Download, Upload } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { useImportLive, useImportUpload } from '@/hooks/useMigration'
import { ErrorState } from '@/components/monitoring/shared/QueryStates'
import { TARGET_PREFIXES } from '@/types/migration'
import type { ImportPreviewResponse, RoleMapping } from '@/types/migration'
import { ConflictList } from './shared'
import { errorMessage } from './errors'

const MAX_BYTES = 1024 * 1024
const PREFIX_OPTIONS = [
  { label: 'Functional (FR_)', value: 'FR_' },
  { label: 'Access (AR_)', value: 'AR_' },
  { label: 'Service (SR_)', value: 'SR_' },
]

interface Props {
  mappings: RoleMapping[]
  onMappingsChange: (m: RoleMapping[]) => void
}

export function ImportNormalizeTab({ mappings, onMappingsChange }: Props) {
  const [prefix, setPrefix] = useState<string>(TARGET_PREFIXES[0])
  const [preview, setPreview] = useState<ImportPreviewResponse | null>(null)
  const [localError, setLocalError] = useState<string | null>(null)
  const fileRef = useRef<HTMLInputElement>(null)
  const upload = useImportUpload()
  const live = useImportLive()

  const accept = (p: ImportPreviewResponse) => {
    setPreview(p)
    onMappingsChange(p.mappings)
  }

  const onFile = (file: File | undefined) => {
    setLocalError(null)
    if (!file) return
    if (!/\.(csv|json|txt)$/i.test(file.name)) return setLocalError('Unsupported file type. Use .csv, .json or .txt')
    if (file.size > MAX_BYTES) return setLocalError('File exceeds the 1 MiB limit')
    upload.mutate({ file, prefix }, { onSuccess: accept })
  }

  const editTarget = (idx: number, value: string) =>
    onMappingsChange(mappings.map((m, i) => (i === idx ? { ...m, target_role: value.toUpperCase() } : m)))

  const err = upload.error ?? live.error
  const pending = upload.isPending || live.isPending

  return (
    <StandardCard
      title="Import & Normalize"
      subtitle="Map legacy roles to InterLock functional standards"
      icon={<Download size={20} />}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 border border-gray-100 dark:border-gray-700 rounded-2xl space-y-4">
            <h4 className="text-xs font-bold text-gray-400 uppercase">Legacy Source</h4>
            <p className="text-xs text-gray-500">
              Upload a CSV (<code>legacy_role,parent_role</code>), JSON list or one-role-per-line TXT (max 1 MiB),
              or scan the live environment for non-conforming roles. Nothing is written by this step.
            </p>
            <input
              ref={fileRef}
              type="file"
              accept=".csv,.json,.txt"
              aria-label="Legacy roles file"
              className="block w-full text-xs"
              onChange={(e) => onFile(e.target.files?.[0])}
            />
            <Button variant="outline" size="sm" icon={<Download size={14} />} isLoading={live.isPending}
              onClick={() => { setLocalError(null); live.mutate(prefix, { onSuccess: accept }) }}>
              Scan live environment
            </Button>
          </div>
          <div className="space-y-4">
            <div className="p-4 bg-blue-50 dark:bg-blue-900/10 rounded-xl border border-blue-100 dark:border-blue-900/50">
              <h5 className="text-[10px] font-bold text-blue-600 uppercase mb-2">Normalization Logic</h5>
              <p className="text-xs text-blue-800 dark:text-blue-400">
                Strips LEGACY_/OLD_ prefixes and environment suffixes, then applies the chosen prefix. Target names are editable below.
              </p>
            </div>
            <Select label="Target Hierarchy" options={PREFIX_OPTIONS} value={prefix}
              onChange={(e) => setPrefix(e.target.value)} />
            {pending && <p className="text-xs text-gray-500 flex items-center gap-2"><Upload size={14} /> Processing...</p>}
          </div>
        </div>

        {(localError || err) && <ErrorState message={localError ?? errorMessage(err, 'Import failed')} />}

        {preview && (
          <div className="space-y-4">
            <p className="text-sm text-gray-600 dark:text-gray-400">
              {preview.mappings.length} of {preview.total_rows} rows mapped from {preview.source}.
              {mappings.length > 0 && ' Mappings are loaded into the Plan & Dry Run tab.'}
            </p>
            {preview.row_errors.length > 0 && (
              <ConflictList title="Rows skipped" conflicts={[{
                severity: 'WARNING', code: 'ROW_ERRORS', message: `${preview.row_errors.length} row(s) skipped`, items: preview.row_errors }]} />
            )}
            <ConflictList conflicts={preview.conflicts} />
            {mappings.length === 0
              ? <p className="text-sm text-gray-500">No importable roles found.</p>
              : (
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead><tr className="text-left text-gray-400 uppercase text-[10px]">
                      <th className="py-2">Legacy role</th><th>Parent</th><th>Target role</th></tr></thead>
                    <tbody>
                      {mappings.map((m, i) => (
                        <tr key={`${m.legacy_role}-${i}`} className="border-t border-gray-100 dark:border-gray-800">
                          <td className="py-2 font-mono">{m.legacy_role ?? '(new)'}</td>
                          <td className="font-mono text-gray-500">{m.parent_role ?? '-'}</td>
                          <td>
                            <input
                              aria-label={`Target role for ${m.legacy_role}`}
                              className="font-mono text-primary-600 bg-transparent border-b border-gray-200 dark:border-gray-700 w-full"
                              value={m.target_role}
                              onChange={(e) => editTarget(i, e.target.value)}
                            />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
          </div>
        )}
      </div>
    </StandardCard>
  )
}

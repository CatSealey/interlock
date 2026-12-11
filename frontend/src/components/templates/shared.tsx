import React, { useState } from 'react'
import { Download, Info } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { useDownload, type DownloadTarget } from '@/hooks/useTemplates'
import { ErrorState } from '@/components/monitoring/shared/QueryStates'
import { errorMessage, thClass } from './utils'

/** Prominent "this is not available yet" notice. Never implies the work happened. */
export function NotImplementedNote({ children }: { children: React.ReactNode }) {
  return (
    <div
      role="note"
      className="flex items-start gap-2 p-3 rounded-lg bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-900/30 text-amber-800 dark:text-amber-300 text-xs"
    >
      <Info size={14} className="mt-0.5 shrink-0" />
      <span>{children}</span>
    </div>
  )
}

interface DownloadButtonProps {
  label: string
  /** Receives the chosen format (ignored by targets with a fixed format). */
  target: (format: string) => DownloadTarget
  formats?: { label: string; value: string }[]
}

/** Format picker (optional) plus a download button that surfaces server errors. */
export function DownloadControl({ label, target, formats }: DownloadButtonProps) {
  const [format, setFormat] = useState(formats?.[0]?.value ?? 'csv')
  const download = useDownload()
  return (
    <div className="space-y-2">
      <div className="flex items-end gap-2">
        {formats && (
          <div className="w-36">
            <Select
              aria-label="Export format"
              value={format}
              onChange={(e) => setFormat(e.target.value)}
              options={formats}
            />
          </div>
        )}
        <Button
          variant="secondary"
          size="sm"
          icon={<Download size={14} />}
          isLoading={download.isPending}
          onClick={() => download.mutate(target(format))}
        >
          {label}
        </Button>
      </div>
      {download.isError && <ErrorState message={errorMessage(download.error, 'Download failed')} />}
    </div>
  )
}

export function DataTable({
  columns,
  children,
}: {
  columns: string[]
  children: React.ReactNode
}) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c} className={thClass}>
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-50 dark:divide-gray-800 text-sm dark:text-gray-300">
          {children}
        </tbody>
      </table>
    </div>
  )
}

export function Pre({ children }: { children: string }) {
  return (
    <pre className="whitespace-pre-wrap text-xs bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl p-4 dark:text-gray-300 max-h-96 overflow-auto">
      {children}
    </pre>
  )
}

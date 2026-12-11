import React from 'react'
import { AlertTriangle, Download, Info, Terminal } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { DdlPlanModel } from '@/models/UserGovernance'
import type { DdlPlan } from '@/types/user-governance'

interface DdlPreviewProps {
  plan?: DdlPlan | null
  title?: string
  fileName?: string
  isLoading?: boolean
  emptyMessage?: string
}

/** Dry-run workbench: the exact statements, plus warnings and blockers. */
export const DdlPreview: React.FC<DdlPreviewProps> = ({
  plan,
  title = 'Dry-Run DDL',
  fileName = 'interlock-plan.sql',
  isLoading = false,
  emptyMessage = 'Complete the form to preview the exact DDL before execution.',
}) => {
  const model = plan ? new DdlPlanModel(plan) : null

  const download = () => {
    if (!model) return
    const blob = new Blob([model.script], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = fileName
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <Card
      title={title}
      icon={<Terminal size={20} />}
      iconColor="text-slate-500"
      extra={
        model && model.statements.length > 0 ? (
          <Button variant="ghost" size="sm" icon={<Download size={14} />} onClick={download}>
            Download DDL
          </Button>
        ) : undefined
      }
    >
      {isLoading ? (
        <p className="py-6 text-center text-xs font-black uppercase tracking-widest text-slate-400">
          Rendering plan...
        </p>
      ) : !model || model.statements.length === 0 ? (
        <p className="py-6 text-center text-sm text-slate-500">{emptyMessage}</p>
      ) : (
        <div className="space-y-3">
          {model.statements.map((statement, index) => (
            <div
              key={`${statement.purpose}-${index}`}
              className="rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900"
            >
              <p className="mb-2 text-[10px] font-black uppercase tracking-widest text-slate-500">
                {statement.purpose}
              </p>
              <pre className="overflow-x-auto whitespace-pre-wrap break-words font-mono text-xs text-slate-700 dark:text-slate-300">
                {statement.statement};
              </pre>
            </div>
          ))}
        </div>
      )}

      {model && model.blockers.length > 0 && (
        <ul className="mt-4 space-y-2">
          {model.blockers.map((blocker) => (
            <li
              key={blocker}
              className="flex items-start gap-2 rounded-xl border border-rose-100 bg-rose-50/60 p-3 text-xs font-medium text-rose-700 dark:border-rose-900/30 dark:bg-rose-900/10 dark:text-rose-300"
            >
              <AlertTriangle size={14} className="mt-0.5 shrink-0" />
              {blocker}
            </li>
          ))}
        </ul>
      )}

      {model && model.warnings.length > 0 && (
        <ul className="mt-3 space-y-2">
          {model.warnings.map((warning) => (
            <li
              key={warning}
              className="flex items-start gap-2 rounded-xl border border-amber-100 bg-amber-50/60 p-3 text-xs font-medium text-amber-700 dark:border-amber-900/30 dark:bg-amber-900/10 dark:text-amber-300"
            >
              <Info size={14} className="mt-0.5 shrink-0" />
              {warning}
            </li>
          ))}
        </ul>
      )}
    </Card>
  )
}

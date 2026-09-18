import { Table } from '@/components/ui/Table'
import { getSeverityColor } from '@/utils/severity'
import type { DriftItem } from '@/types/rbac'
import { CheckCircle } from 'lucide-react'

interface ReconciliationTableProps {
  data: DriftItem[]
  emptyMessage?: string
}

export function ReconciliationTable({ data }: ReconciliationTableProps) {
  if (data.length === 0) {
    return (
      <div className="p-12 text-center bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-sm">
        <div className="w-16 h-16 bg-emerald-50 dark:bg-emerald-900/20 rounded-full flex items-center justify-center mx-auto mb-4">
          <CheckCircle size={32} className="text-emerald-500" />
        </div>
        <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-1">Perfect Alignment</h3>
        <p className="text-slate-600 dark:text-slate-400 font-medium">
          No drift detected. Your role hierarchy is perfectly balanced.
        </p>
      </div>
    )
  }

  const columns = [
    {
      header: 'Role Name',
      accessorKey: 'role_name',
      className: 'font-bold text-slate-900 dark:text-white uppercase tracking-tight',
    },
    {
      header: 'Expected State',
      accessorKey: 'expected_state',
      className: 'font-mono text-xs text-slate-500',
    },
    {
      header: 'Actual State',
      accessorKey: 'actual_state',
      className: 'font-mono text-xs text-slate-500',
    },
    {
      header: 'Severity',
      accessorKey: 'severity',
      render: (value: string) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider ${getSeverityColor(value)}`}>
          {value}
        </span>
      ),
    },
  ]

  return (
    <div className="bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-2xl overflow-hidden shadow-sm">
      <Table
        data={data}
        columns={columns}
        keyExtractor={(item) => item.role_name + item.expected_state + item.actual_state}
      />
    </div>
  )
}

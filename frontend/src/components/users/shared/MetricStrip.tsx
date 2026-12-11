import React from 'react'
import { Badge } from '@/components/ui/Badge'
import type { BadgeVariant } from '@/models/UserGovernance'

export interface Metric {
  label: string
  value: string | number
  variant?: BadgeVariant
  hint?: string
}

interface MetricStripProps {
  metrics: Metric[]
  actions?: React.ReactNode
  isLoading?: boolean
}

/** The header metric row shared by every User Management tab. */
export const MetricStrip: React.FC<MetricStripProps> = ({ metrics, actions, isLoading }) => (
  <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
    <div className="grid flex-1 grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-6">
      {metrics.map((metric) => (
        <div
          key={metric.label}
          className="rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900"
        >
          <p className="mb-1 text-[10px] font-black uppercase tracking-widest text-slate-500">
            {metric.label}
          </p>
          <div className="flex items-center gap-2">
            <span className="text-2xl font-black tracking-tighter dark:text-white">
              {isLoading ? '--' : metric.value}
            </span>
            {metric.variant && !isLoading && (
              <Badge variant={metric.variant} size="sm">
                {metric.hint || '!'}
              </Badge>
            )}
          </div>
        </div>
      ))}
    </div>
    {actions && <div className="flex flex-wrap gap-3">{actions}</div>}
  </div>
)

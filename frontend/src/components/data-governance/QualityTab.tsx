import React, { useState } from 'react'
import { BarChart2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useDataAssets, useGovernanceSummary, useQualityMetrics, useRecordQualityMetric } from '@/hooks/useDataGovernance'
import { QUALITY_STATUSES, type QualityStatus } from '@/types/data-governance'
import { EmptyState, ErrorState, LoadingState, MutationError, StatTile, buttonClass, formatDate, inputClass } from './shared'

export const QualityTab: React.FC = () => {
  const metrics = useQualityMetrics()
  const summary = useGovernanceSummary()
  const assets = useDataAssets()
  const record = useRecordQualityMetric()
  const [form, setForm] = useState({ metric_id: '', asset_id: '', metric_name: '', status: 'GOOD' as QualityStatus, score: '' })

  const nameOf = (id: string) => assets.data?.find((a) => a.asset_id === id)?.asset_name ?? id
  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm({ ...form, [k]: e.target.value })

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    record.mutate(
      { ...form, score: Number(form.score) },
      { onSuccess: () => setForm({ ...form, metric_id: '', metric_name: '', score: '' }) },
    )
  }

  const s = summary.data
  return (
    <StandardCard title="Data Quality Metrics" subtitle="Recorded quality measurements per asset" icon={<BarChart2 size={20} />}>
      {s && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <StatTile label="Average Score" value={s.average_quality_score === null ? 'No data' : `${s.average_quality_score}%`} />
          <StatTile label="Metrics Recorded" value={s.quality_metric_count} />
          {(['EXCELLENT', 'POOR'] as const).map((k) => (
            <StatTile key={k} label={k} value={s.quality_by_status[k] ?? 0} />
          ))}
        </div>
      )}

      {metrics.isLoading ? <LoadingState /> :
       metrics.error ? <ErrorState what="quality metrics" error={metrics.error} /> :
       (metrics.data ?? []).length === 0 ? <EmptyState message="No quality metrics recorded yet." /> : (
        <div className="overflow-x-auto border border-gray-100 dark:border-gray-800 rounded-xl mb-8">
          <table className="w-full text-left text-xs">
            <thead className="bg-gray-50 dark:bg-gray-900/80 text-gray-400 uppercase font-bold">
              <tr><th className="px-6 py-4">Dataset</th><th className="px-6 py-4">Metric</th><th className="px-6 py-4">Score</th><th className="px-6 py-4">Status</th><th className="px-6 py-4">Measured</th></tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {metrics.data!.map((m) => (
                <tr key={m.metric_id}>
                  <td className="px-6 py-4 font-bold dark:text-white">{nameOf(m.asset_id)}</td>
                  <td className="px-6 py-4 text-gray-500">{m.metric_name}</td>
                  <td className="px-6 py-4 font-mono dark:text-gray-300">{m.score}</td>
                  <td className="px-6 py-4 dark:text-gray-300">{m.status}</td>
                  <td className="px-6 py-4 text-gray-500">{formatDate(m.measured_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <h4 className="text-sm font-bold dark:text-white mb-4">Record Metric</h4>
      <form onSubmit={submit} className="grid grid-cols-1 md:grid-cols-6 gap-4">
        <input className={inputClass} required placeholder="Metric ID" aria-label="Metric ID" value={form.metric_id} onChange={set('metric_id')} />
        <select className={inputClass} required aria-label="Asset" value={form.asset_id} onChange={set('asset_id')}>
          <option value="">Select asset...</option>
          {(assets.data ?? []).map((a) => <option key={a.asset_id} value={a.asset_id}>{a.asset_name}</option>)}
        </select>
        <input className={inputClass} required placeholder="Metric name" aria-label="Metric name" value={form.metric_name} onChange={set('metric_name')} />
        <select className={inputClass} aria-label="Status" value={form.status} onChange={set('status')}>
          {QUALITY_STATUSES.map((q) => <option key={q}>{q}</option>)}
        </select>
        <input className={inputClass} required type="number" min={0} max={100} placeholder="Score 0-100" aria-label="Score" value={form.score} onChange={set('score')} />
        <button type="submit" className={buttonClass} disabled={record.isPending}>Record</button>
      </form>
      <MutationError error={record.error} />
    </StandardCard>
  )
}

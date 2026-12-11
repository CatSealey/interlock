import React, { useState } from 'react'
import { Share2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import {
  useAssetLineage, useDataAssets, useDeleteLineage, useLineageFlows, useTrackLineage,
} from '@/hooks/useDataGovernance'
import { RELATIONSHIP_TYPES, type RelationshipType } from '@/types/data-governance'
import { EmptyState, ErrorState, LoadingState, MutationError, buttonClass, inputClass } from './shared'

export const LineageTab: React.FC = () => {
  const assets = useDataAssets()
  const flows = useLineageFlows()
  const track = useTrackLineage()
  const del = useDeleteLineage()
  const [selected, setSelected] = useState<string>('')
  const detail = useAssetLineage(selected || null)
  const [form, setForm] = useState({ lineage_id: '', source_asset_id: '', target_asset_id: '', relationship_type: 'FEEDS_INTO' as RelationshipType })

  const nameOf = (id: string) => assets.data?.find((a) => a.asset_id === id)?.asset_name ?? id
  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm({ ...form, [k]: e.target.value })

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    track.mutate(form, { onSuccess: () => setForm({ ...form, lineage_id: '' }) })
  }

  const assetOptions = (
    <>
      <option value="">Select asset...</option>
      {(assets.data ?? []).map((a) => <option key={a.asset_id} value={a.asset_id}>{a.asset_name}</option>)}
    </>
  )

  return (
    <StandardCard
      title="Data Lineage & Tracking"
      subtitle="Data flow and dependencies between registered assets"
      icon={<Share2 size={20} />}
    >
      <div className="mb-8">
        <label className="block text-xs font-bold text-gray-400 uppercase mb-2" htmlFor="lineage-asset">Lineage Search</label>
        <select id="lineage-asset" className={`${inputClass} w-full`} value={selected} onChange={(e) => setSelected(e.target.value)}>
          {assetOptions}
        </select>
      </div>

      {selected && (
        detail.isLoading ? <LoadingState /> :
        detail.error ? <ErrorState what="asset lineage" error={detail.error} /> :
        detail.data ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
            <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
              <h4 className="font-bold text-sm dark:text-white mb-4">Upstream (Sources)</h4>
              {detail.data.upstream.length === 0 ? <p className="text-xs text-gray-500">No upstream flows.</p> : (
                <ul className="space-y-3 text-xs text-gray-600 dark:text-gray-400">
                  {detail.data.upstream.map((f) => <li key={f.lineage_id}>• {nameOf(f.source_asset_id)} ({f.relationship_type})</li>)}
                </ul>
              )}
            </div>
            <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
              <h4 className="font-bold text-sm dark:text-white mb-4">Downstream Uses</h4>
              {detail.data.downstream.length === 0 ? <p className="text-xs text-gray-500">No downstream flows.</p> : (
                <ul className="space-y-3 text-xs text-gray-600 dark:text-gray-400">
                  {detail.data.downstream.map((f) => <li key={f.lineage_id}>• {nameOf(f.target_asset_id)} ({f.relationship_type})</li>)}
                </ul>
              )}
            </div>
          </div>
        ) : null
      )}

      <h4 className="text-sm font-bold dark:text-white mb-4">All Lineage Flows</h4>
      {flows.isLoading ? <LoadingState /> :
       flows.error ? <ErrorState what="lineage flows" error={flows.error} /> :
       (flows.data ?? []).length === 0 ? <EmptyState message="No lineage flows tracked yet." /> : (
        <div className="overflow-x-auto border border-gray-100 dark:border-gray-800 rounded-xl mb-8">
          <table className="w-full text-left text-xs">
            <thead className="bg-gray-50 dark:bg-gray-900/80 text-gray-400 uppercase font-bold">
              <tr><th className="px-6 py-4">Source</th><th className="px-6 py-4">Relationship</th><th className="px-6 py-4">Target</th><th className="px-6 py-4" /></tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {flows.data!.map((f) => (
                <tr key={f.lineage_id}>
                  <td className="px-6 py-4 dark:text-white">{nameOf(f.source_asset_id)}</td>
                  <td className="px-6 py-4 text-gray-500">{f.relationship_type}</td>
                  <td className="px-6 py-4 dark:text-white">{nameOf(f.target_asset_id)}</td>
                  <td className="px-6 py-4">
                    <button className="text-[10px] font-bold text-rose-600 uppercase" disabled={del.isPending} onClick={() => del.mutate(f.lineage_id)} aria-label={`Delete flow ${f.lineage_id}`}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <MutationError error={del.error} />

      <h4 className="text-sm font-bold dark:text-white mb-4">Track New Flow</h4>
      <form onSubmit={submit} className="grid grid-cols-1 md:grid-cols-5 gap-4">
        <input className={inputClass} required placeholder="Lineage ID" aria-label="Lineage ID" value={form.lineage_id} onChange={set('lineage_id')} />
        <select className={inputClass} required aria-label="Source asset" value={form.source_asset_id} onChange={set('source_asset_id')}>{assetOptions}</select>
        <select className={inputClass} aria-label="Relationship" value={form.relationship_type} onChange={set('relationship_type')}>
          {RELATIONSHIP_TYPES.map((r) => <option key={r}>{r}</option>)}
        </select>
        <select className={inputClass} required aria-label="Target asset" value={form.target_asset_id} onChange={set('target_asset_id')}>{assetOptions}</select>
        <button type="submit" className={buttonClass} disabled={track.isPending}>Track Lineage</button>
      </form>
      <MutationError error={track.error} />
    </StandardCard>
  )
}

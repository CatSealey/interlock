import React, { useState } from 'react'
import { Tag } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import {
  useApplyLabel, useClassifications, useCreateClassification, useDataAssets, useGovernanceSummary,
} from '@/hooks/useDataGovernance'
import { CLASSIFICATION_LEVELS, type ClassificationLevel } from '@/types/data-governance'
import { EmptyState, ErrorState, LoadingState, MutationError, buttonClass, inputClass } from './shared'

export const SensitivityLabelsTab: React.FC = () => {
  const summary = useGovernanceSummary()
  const classifications = useClassifications()
  const assets = useDataAssets()
  const apply = useApplyLabel()
  const create = useCreateClassification()
  const [assetId, setAssetId] = useState('')
  const [level, setLevel] = useState<ClassificationLevel>('PUBLIC')
  const [steward, setSteward] = useState('')
  const [cls, setCls] = useState({ classification_id: '', classification_name: '', level: 'CONFIDENTIAL' as ClassificationLevel, retention_days: '2555' })

  const submitLabel = (e: React.FormEvent) => {
    e.preventDefault()
    apply.mutate({ assetId, request: { classification: level, steward_email: steward || undefined } })
  }
  const submitCls = (e: React.FormEvent) => {
    e.preventDefault()
    create.mutate(
      { ...cls, retention_days: Number(cls.retention_days) },
      { onSuccess: () => setCls({ ...cls, classification_id: '', classification_name: '' }) },
    )
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <StandardCard title="Classification Summary" subtitle="Assets per sensitivity level" icon={<Tag size={20} />}>
        {summary.isLoading ? <LoadingState /> :
         summary.error ? <ErrorState what="classification summary" error={summary.error} /> :
         !summary.data || summary.data.total_assets === 0 ? <EmptyState message="No assets registered, so nothing is classified yet." /> : (
          <table className="w-full text-left text-xs">
            <thead className="text-gray-400 uppercase font-bold"><tr><th className="py-2">Level</th><th>Assets</th><th>Coverage</th></tr></thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {summary.data.classification_coverage.map((c) => (
                <tr key={c.level}><td className="py-3 font-bold dark:text-white">{c.level}</td><td className="dark:text-gray-300">{c.assets}</td><td className="dark:text-gray-300">{c.coverage_pct}%</td></tr>
              ))}
            </tbody>
          </table>
        )}
      </StandardCard>

      <StandardCard title="Label Assets" subtitle="Apply a sensitivity level to an asset" icon={<Tag size={20} />}>
        <form onSubmit={submitLabel} className="space-y-4">
          <select className={`${inputClass} w-full`} required aria-label="Asset to label" value={assetId} onChange={(e) => setAssetId(e.target.value)}>
            <option value="">Select asset to label...</option>
            {(assets.data ?? []).map((a) => <option key={a.asset_id} value={a.asset_id}>{a.asset_name} ({a.classification})</option>)}
          </select>
          <select className={`${inputClass} w-full`} aria-label="Sensitivity level" value={level} onChange={(e) => setLevel(e.target.value as ClassificationLevel)}>
            {CLASSIFICATION_LEVELS.map((l) => <option key={l}>{l}</option>)}
          </select>
          <input className={`${inputClass} w-full`} type="email" placeholder="Steward email (required for sensitive levels)" aria-label="Steward email" value={steward} onChange={(e) => setSteward(e.target.value)} />
          <button type="submit" className={buttonClass} disabled={apply.isPending}>Apply Label</button>
          {apply.isSuccess && <p role="status" className="text-xs text-emerald-600">Label applied.</p>}
          <MutationError error={apply.error} />
        </form>
      </StandardCard>

      <StandardCard title="Classification Definitions" subtitle="Retention and access rules" icon={<Tag size={20} />}>
        {classifications.isLoading ? <LoadingState /> :
         classifications.error ? <ErrorState what="classifications" error={classifications.error} /> :
         (classifications.data ?? []).length === 0 ? <EmptyState message="No classification definitions yet." /> : (
          <div className="space-y-3">
            {classifications.data!.map((c) => (
              <div key={c.classification_id} className="p-4 bg-gray-50/50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl">
                <p className="font-bold text-sm dark:text-white">{c.classification_name} <span className="text-xs text-gray-400">({c.level})</span></p>
                <p className="text-xs text-gray-500">Retention {c.retention_days} days{c.access_restricted ? ' - access restricted' : ''}</p>
                {c.description && <p className="text-xs text-gray-500">{c.description}</p>}
              </div>
            ))}
          </div>
        )}
      </StandardCard>

      <StandardCard title="Create Classification" subtitle="Define a new classification" icon={<Tag size={20} />}>
        <form onSubmit={submitCls} className="space-y-4">
          <input className={`${inputClass} w-full`} required placeholder="Classification ID" aria-label="Classification ID" value={cls.classification_id} onChange={(e) => setCls({ ...cls, classification_id: e.target.value })} />
          <input className={`${inputClass} w-full`} required placeholder="Name" aria-label="Classification name" value={cls.classification_name} onChange={(e) => setCls({ ...cls, classification_name: e.target.value })} />
          <select className={`${inputClass} w-full`} aria-label="Level" value={cls.level} onChange={(e) => setCls({ ...cls, level: e.target.value as ClassificationLevel })}>
            {CLASSIFICATION_LEVELS.map((l) => <option key={l}>{l}</option>)}
          </select>
          <input className={`${inputClass} w-full`} type="number" min={0} aria-label="Retention days" value={cls.retention_days} onChange={(e) => setCls({ ...cls, retention_days: e.target.value })} />
          <button type="submit" className={buttonClass} disabled={create.isPending}>Create Classification</button>
          <MutationError error={create.error} />
        </form>
      </StandardCard>
    </div>
  )
}

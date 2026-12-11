import React, { useMemo, useState } from 'react'
import { Book } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useDataAssets, useDeleteAsset, useGovernanceSummary, useRegisterAsset } from '@/hooks/useDataGovernance'
import { ASSET_TYPES, CLASSIFICATION_LEVELS, type AssetType, type ClassificationLevel } from '@/types/data-governance'
import { EmptyState, ErrorState, LoadingState, MutationError, StatTile, buttonClass, formatDate, inputClass } from './shared'

export const AssetCatalogTab: React.FC = () => {
  const assets = useDataAssets()
  const summary = useGovernanceSummary()
  const register = useRegisterAsset()
  const remove = useDeleteAsset()
  const [search, setSearch] = useState('')
  const [form, setForm] = useState({
    asset_id: '', asset_name: '', asset_type: 'TABLE' as AssetType,
    classification: 'PUBLIC' as ClassificationLevel, owner: '', steward_email: '', description: '',
  })

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase()
    return (assets.data ?? []).filter(
      (a) => !q || a.asset_name.toLowerCase().includes(q) || a.asset_id.toLowerCase().includes(q) || a.owner.toLowerCase().includes(q),
    )
  }, [assets.data, search])

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    register.mutate(
      {
        ...form,
        steward_email: form.steward_email || undefined,
        description: form.description || undefined,
      },
      { onSuccess: () => setForm({ ...form, asset_id: '', asset_name: '', description: '' }) },
    )
  }

  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm({ ...form, [k]: e.target.value })

  const s = summary.data
  return (
    <div className="space-y-8">
      <StandardCard
        title="Enterprise Asset Catalog"
        subtitle="Registered data assets across the organization"
        icon={<Book size={20} />}
        extra={
          <input
            type="text"
            aria-label="Search catalog"
            placeholder="Search catalog..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className={inputClass}
          />
        }
      >
        {summary.isLoading ? (
          <LoadingState />
        ) : summary.error ? (
          <ErrorState what="catalog summary" error={summary.error} />
        ) : s ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <StatTile label="Total Assets" value={s.total_assets} />
            <StatTile label="Sensitive Data" value={`${s.sensitive_assets} assets`} hint="Confidential / Restricted" />
            <StatTile label="With Steward" value={`${s.steward_coverage_pct}%`} hint={`${s.assets_with_steward} assets`} />
            <StatTile label="Lineage Flows" value={s.lineage_flows} />
          </div>
        ) : null}

        {assets.isLoading ? (
          <LoadingState label="Loading assets..." />
        ) : assets.error ? (
          <ErrorState what="assets" error={assets.error} />
        ) : filtered.length === 0 ? (
          <EmptyState message={search ? 'No assets match your search.' : 'No assets registered yet. Register one below.'} />
        ) : (
          <div className="overflow-x-auto border border-gray-100 dark:border-gray-800 rounded-xl">
            <table className="w-full text-left text-xs">
              <thead className="bg-gray-50 dark:bg-gray-900/80 text-gray-400 uppercase font-bold">
                <tr>
                  <th className="px-6 py-4">Asset Name</th>
                  <th className="px-6 py-4">Type</th>
                  <th className="px-6 py-4">Owner</th>
                  <th className="px-6 py-4">Classification</th>
                  <th className="px-6 py-4">Steward</th>
                  <th className="px-6 py-4">Modified</th>
                  <th className="px-6 py-4" />
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {filtered.map((a) => (
                  <tr key={a.asset_id}>
                    <td className="px-6 py-4 font-bold dark:text-white">{a.asset_name}</td>
                    <td className="px-6 py-4 text-gray-500">{a.asset_type}</td>
                    <td className="px-6 py-4 text-gray-500">{a.owner}</td>
                    <td className="px-6 py-4 dark:text-gray-300">{a.classification}</td>
                    <td className="px-6 py-4 text-gray-500">{a.steward_email ?? '-'}</td>
                    <td className="px-6 py-4 text-gray-500">{formatDate(a.last_modified_at)}</td>
                    <td className="px-6 py-4">
                      <button
                        className="text-[10px] font-bold text-rose-600 uppercase disabled:opacity-50"
                        disabled={remove.isPending}
                        onClick={() => remove.mutate(a.asset_id)}
                        aria-label={`Delete ${a.asset_name}`}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <MutationError error={remove.error} />
      </StandardCard>

      <StandardCard title="Register Asset" subtitle="Add a data asset to the catalog" icon={<Book size={20} />}>
        <form onSubmit={submit} className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <input className={inputClass} required placeholder="Asset ID" aria-label="Asset ID" value={form.asset_id} onChange={set('asset_id')} />
          <input className={inputClass} required placeholder="Asset name" aria-label="Asset name" value={form.asset_name} onChange={set('asset_name')} />
          <select className={inputClass} aria-label="Asset type" value={form.asset_type} onChange={set('asset_type')}>
            {ASSET_TYPES.map((t) => <option key={t}>{t}</option>)}
          </select>
          <input className={inputClass} required type="email" placeholder="Owner email" aria-label="Owner email" value={form.owner} onChange={set('owner')} />
          <select className={inputClass} aria-label="Classification" value={form.classification} onChange={set('classification')}>
            {CLASSIFICATION_LEVELS.map((l) => <option key={l}>{l}</option>)}
          </select>
          <input className={inputClass} type="email" placeholder="Steward email (required if sensitive)" aria-label="Steward email" value={form.steward_email} onChange={set('steward_email')} />
          <input className={`${inputClass} md:col-span-2`} placeholder="Description" aria-label="Description" value={form.description} onChange={set('description')} />
          <button type="submit" className={buttonClass} disabled={register.isPending}>
            {register.isPending ? 'Registering...' : 'Register Asset'}
          </button>
        </form>
        <MutationError error={register.error} />
      </StandardCard>
    </div>
  )
}

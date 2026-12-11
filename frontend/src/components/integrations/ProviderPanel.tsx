import { useEffect, useState } from 'react'
import { Play, Save, Trash2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import {
  useDeleteProvider,
  useIntegrationProviders,
  useRunProviderAction,
  useSaveProvider,
} from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import type { ConfigValue, IntegrationActionResult, IntegrationCategory } from '@/types/integrations'
import { Notice, StatusPill, errorMessage, formatTimestamp, inputClass } from './shared'

interface ProviderPanelProps {
  category: IntegrationCategory
  title: string
  subtitle: string
  icon: React.ReactNode
}

const ACTION_LABELS: Record<string, string> = {
  test: 'Test Connection',
  sync: 'Sync Directory',
  sync_users: 'Sync Users',
  trigger_job: 'Trigger Job Run',
}

/** Generic configuration form for the notifications / data tools / identity provider tabs. */
export function ProviderPanel({ category, title, subtitle, icon }: ProviderPanelProps) {
  const { data: providers = [], isLoading, error } = useIntegrationProviders(category)
  const save = useSaveProvider()
  const remove = useDeleteProvider()
  const runAction = useRunProviderAction()
  const [selected, setSelected] = useState<string>('')
  const [form, setForm] = useState<Record<string, ConfigValue>>({})
  const [enabled, setEnabled] = useState(true)
  const [result, setResult] = useState<IntegrationActionResult | null>(null)

  const current = providers.find((p) => p.provider === selected) ?? providers[0]

  useEffect(() => {
    if (!current) return
    const initial: Record<string, ConfigValue> = {}
    current.fields.forEach((f) => {
      const saved = current.config[f.key]
      initial[f.key] = saved ?? f.default ?? (f.kind === 'bool' ? false : '')
    })
    setForm(initial)
    setEnabled(current.configured ? current.enabled : true)
    setResult(null)
    // re-seed only when switching provider or server data changes
  }, [current?.provider, current?.last_updated, current?.configured]) // eslint-disable-line react-hooks/exhaustive-deps

  if (isLoading) return <LoadingState />
  if (error) return <ErrorState message={errorMessage(error)} />
  if (!current) return <EmptyState message="No integrations available." />

  const onSave = () => save.mutate({ provider: current.provider, request: { config: form, enabled } })

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <div className="lg:col-span-2">
        <StandardCard title={title} subtitle={subtitle} icon={icon}>
          <div className="mb-6">
            <Select
              aria-label="Integration"
              value={current.provider}
              onChange={(e) => setSelected(e.target.value)}
              options={providers.map((p) => ({ label: p.label, value: p.provider }))}
            />
          </div>
          <div className="space-y-4 p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-700">
            <h4 className="text-xs font-bold dark:text-white">Configuration</h4>
            {current.fields.map((field) => (
              <label key={field.key} className="block space-y-1">
                {field.kind === 'bool' ? (
                  <span className="flex items-center gap-2 text-xs dark:text-gray-300">
                    <input
                      type="checkbox"
                      checked={Boolean(form[field.key])}
                      onChange={(e) => setForm({ ...form, [field.key]: e.target.checked })}
                    />
                    {field.label}
                  </span>
                ) : (
                  <>
                    <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                      {field.label}
                    </span>
                    {field.kind === 'textarea' ? (
                      <textarea
                        className={`${inputClass} h-20`}
                        placeholder={field.placeholder}
                        value={String(form[field.key] ?? '')}
                        onChange={(e) => setForm({ ...form, [field.key]: e.target.value })}
                      />
                    ) : (
                      <input
                        type="text"
                        className={inputClass}
                        placeholder={field.placeholder}
                        value={String(form[field.key] ?? '')}
                        onChange={(e) => setForm({ ...form, [field.key]: e.target.value })}
                      />
                    )}
                  </>
                )}
              </label>
            ))}
            <label className="flex items-center gap-2 text-xs dark:text-gray-300">
              <input type="checkbox" checked={enabled} onChange={(e) => setEnabled(e.target.checked)} />
              Enabled
            </label>
          </div>

          {current.secret_fields.length > 0 && (
            <div className="mt-4">
              <Notice tone="warn">
                Secrets are not stored by this page: {current.secret_fields.join(', ')}. Provision
                them out-of-band; no secret value is ever sent to or returned by the API.
              </Notice>
            </div>
          )}

          <div className="flex flex-wrap gap-3 mt-6">
            <Button variant="primary" size="md" icon={<Save size={14} />} isLoading={save.isPending} onClick={onSave}>
              Save Configuration
            </Button>
            {current.configured && (
              <Button
                variant="danger"
                size="md"
                icon={<Trash2 size={14} />}
                isLoading={remove.isPending}
                onClick={() => remove.mutate(current.provider)}
              >
                Remove
              </Button>
            )}
            {current.actions.map((action) => (
              <Button
                key={action}
                variant="secondary"
                size="md"
                icon={<Play size={14} />}
                disabled={runAction.isPending}
                onClick={() =>
                  runAction.mutate(
                    { provider: current.provider, action },
                    { onSuccess: setResult },
                  )
                }
              >
                {ACTION_LABELS[action] ?? action}
              </Button>
            ))}
          </div>

          <div className="mt-4 space-y-3" aria-live="polite">
            {save.isSuccess && !save.isPending && <Notice>Configuration saved (non-secret fields).</Notice>}
            {save.isError && <ErrorState message={errorMessage(save.error)} />}
            {remove.isError && <ErrorState message={errorMessage(remove.error)} />}
            {runAction.isError && <ErrorState message={errorMessage(runAction.error)} />}
            {result && (
              <Notice tone="warn">
                <strong>{result.status.replace('_', ' ')}</strong>: {result.message}
              </Notice>
            )}
          </div>
        </StandardCard>
      </div>

      <div className="space-y-4">
        <StandardCard title="Status" subtitle="Saved state" icon={icon}>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center">
              <span className="text-gray-400 uppercase font-bold text-[10px]">Status</span>
              <StatusPill status={current.status} />
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400 uppercase font-bold text-[10px]">Last saved</span>
              <span className="dark:text-white">{formatTimestamp(current.last_updated)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400 uppercase font-bold text-[10px]">Connectivity</span>
              <span className="dark:text-white">Not verified</span>
            </div>
          </div>
        </StandardCard>
        <div className="space-y-2">
          {providers.map((p) => (
            <div
              key={p.provider}
              className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl"
            >
              <span className="text-xs font-bold dark:text-white">{p.label}</span>
              <StatusPill status={p.status} />
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

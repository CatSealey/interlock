import { useState } from 'react'
import { Anchor, Play, Save, Trash2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import {
  useDeleteWebhook,
  useSaveWebhook,
  useTestWebhook,
  useWebhookMeta,
  useWebhooks,
} from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import type { IntegrationActionResult, Webhook, WebhookRequest } from '@/types/integrations'
import { Notice, StatusPill, errorMessage, inputClass } from './shared'

const DEFAULT_TEMPLATE = '{"role": "{{role}}", "user": "{{user}}", "timestamp": "{{timestamp}}"}'

const emptyForm = (): WebhookRequest => ({
  name: '',
  target_url: '',
  auth_method: 'Bearer Token',
  body_template: DEFAULT_TEMPLATE,
  max_retries: 3,
  backoff_multiplier: 2,
  events: [],
  enabled: true,
})

export function WebhooksPanel() {
  const { data: webhooks = [], isLoading, error } = useWebhooks()
  const { data: meta } = useWebhookMeta()
  const save = useSaveWebhook()
  const remove = useDeleteWebhook()
  const test = useTestWebhook()
  const [form, setForm] = useState<WebhookRequest>(emptyForm())
  const [editing, setEditing] = useState(false)
  const [result, setResult] = useState<IntegrationActionResult | null>(null)

  const edit = (w: Webhook) => {
    // The stored target URL is secret-bearing and never returned: it must be re-entered.
    setForm({
      name: w.name, target_url: '', auth_method: w.auth_method, body_template: w.body_template,
      max_retries: w.max_retries, backoff_multiplier: w.backoff_multiplier, events: w.events,
      enabled: w.enabled,
    })
    setEditing(true)
  }

  const toggleEvent = (event: string) =>
    setForm({
      ...form,
      events: form.events.includes(event) ? form.events.filter((e) => e !== event) : [...form.events, event],
    })

  const onSave = () =>
    save.mutate(
      { request: form, existing: editing },
      { onSuccess: () => { setForm(emptyForm()); setEditing(false) } },
    )

  return (
    <StandardCard
      title="Custom Webhooks"
      subtitle="Configure event-driven triggers and integration endpoints"
      icon={<Anchor size={20} />}
    >
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="space-y-4 p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
          <h4 className="text-xs font-bold dark:text-white uppercase tracking-widest">
            {editing ? `Edit Webhook: ${form.name}` : 'Webhook Builder'}
          </h4>
          <input
            type="text" aria-label="Webhook name" className={inputClass} disabled={editing}
            placeholder="Webhook Name (e.g., role_change_notifier)"
            value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
          <input
            type="text" aria-label="Target URL" className={inputClass}
            placeholder="Target URL (https://api.company.com/webhooks)"
            value={form.target_url} onChange={(e) => setForm({ ...form, target_url: e.target.value })}
          />
          <Select
            aria-label="Auth method"
            value={form.auth_method}
            onChange={(e) => setForm({ ...form, auth_method: e.target.value })}
            options={(meta?.auth_methods ?? ['Bearer Token', 'API Key', 'OAuth 2.0', 'None']).map((m) => ({ label: m, value: m }))}
          />
          <Notice tone="warn">
            Auth credentials are not stored by this page. Provision them out-of-band.
          </Notice>
          <textarea
            aria-label="Body template" className={`${inputClass} font-mono h-24`}
            value={form.body_template} onChange={(e) => setForm({ ...form, body_template: e.target.value })}
          />
          <div className="grid grid-cols-2 gap-3">
            <label className="text-[10px] font-bold text-gray-400 uppercase">
              Max retries
              <input
                type="number" min={1} max={5} className={inputClass} value={form.max_retries}
                onChange={(e) => setForm({ ...form, max_retries: Number(e.target.value) })}
              />
            </label>
            <label className="text-[10px] font-bold text-gray-400 uppercase">
              Backoff multiplier
              <input
                type="number" min={1} max={5} step={0.5} className={inputClass} value={form.backoff_multiplier}
                onChange={(e) => setForm({ ...form, backoff_multiplier: Number(e.target.value) })}
              />
            </label>
          </div>
          <label className="flex items-center gap-2 text-xs dark:text-gray-300">
            <input type="checkbox" checked={form.enabled} onChange={(e) => setForm({ ...form, enabled: e.target.checked })} />
            Enabled
          </label>
          <h4 className="text-xs font-bold dark:text-white uppercase tracking-widest pt-2">Event Triggers</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {(meta?.events ?? []).map((event) => (
              <label key={event} className="flex items-center gap-2 p-2 text-xs bg-white dark:bg-gray-800 rounded-lg border border-gray-100 dark:border-gray-800 dark:text-gray-300">
                <input type="checkbox" checked={form.events.includes(event)} onChange={() => toggleEvent(event)} />
                {event}
              </label>
            ))}
          </div>
          <div className="flex gap-3">
            <Button variant="primary" size="md" icon={<Save size={14} />} isLoading={save.isPending} onClick={onSave}>
              {editing ? 'Update Webhook' : 'Save Webhook'}
            </Button>
            {editing && (
              <Button variant="ghost" size="md" onClick={() => { setForm(emptyForm()); setEditing(false) }}>
                Cancel
              </Button>
            )}
          </div>
          {save.isError && <ErrorState message={errorMessage(save.error)} />}
        </div>

        <div className="space-y-4">
          <h4 className="text-sm font-bold dark:text-white">Configured Webhooks</h4>
          {isLoading && <LoadingState />}
          {error && <ErrorState message={errorMessage(error)} />}
          {!isLoading && !error && webhooks.length === 0 && <EmptyState message="No webhooks configured yet." />}
          {webhooks.map((w) => (
            <div key={w.name} className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
              <div className="flex justify-between items-start">
                <div>
                  <p className="text-sm font-bold font-mono dark:text-white">{w.name}</p>
                  <p className="text-xs text-gray-500">{w.target_url_masked}</p>
                  <p className="text-[10px] text-gray-400 mt-1">
                    {w.events.length} event(s) · {w.auth_method} · {w.max_retries} retries
                  </p>
                </div>
                <StatusPill status={w.status} />
              </div>
              <div className="flex gap-2 mt-3">
                <Button variant="outline" size="sm" onClick={() => edit(w)}>Edit</Button>
                <Button
                  variant="secondary" size="sm" icon={<Play size={12} />}
                  onClick={() => test.mutate(w.name, { onSuccess: setResult })}
                >
                  Test Delivery
                </Button>
                <Button variant="danger" size="sm" icon={<Trash2 size={12} />} onClick={() => remove.mutate(w.name)}>
                  Delete
                </Button>
              </div>
            </div>
          ))}
          {result && (
            <Notice tone="warn"><strong>{result.status.replace('_', ' ')}</strong>: {result.message}</Notice>
          )}
          {(remove.isError || test.isError) && <ErrorState message={errorMessage(remove.error ?? test.error)} />}
        </div>
      </div>
    </StandardCard>
  )
}

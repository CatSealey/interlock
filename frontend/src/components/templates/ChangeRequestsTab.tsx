import { useState } from 'react'
import { PenTool } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useChangeRequests, useRoleRegister, useSubmitChangeRequest } from '@/hooks/useTemplates'
import type { ChangeRequestCreate } from '@/types/templates'
import { NotImplementedNote } from './shared'
import { errorMessage, inputClass, labelClass } from './utils'

const EMPTY: ChangeRequestCreate = {
  requester_name: '',
  requester_email: '',
  manager_name: '',
  change_type: 'GRANT',
  affected_user: '',
  roles_to_grant: [],
  roles_to_revoke: [],
  business_justification: '',
  urgency: 'NORMAL',
  request_sod_bypass: false,
}

export function ChangeRequestsTab() {
  const requests = useChangeRequests()
  const submit = useSubmitChangeRequest()
  const roles = useRoleRegister({})
  const [form, setForm] = useState<ChangeRequestCreate>(EMPTY)
  const [submittedId, setSubmittedId] = useState<string | null>(null)

  const roleOptions = (roles.data?.roles ?? []).map((r) => ({ label: r.role_name, value: r.role_name }))
  const set = <K extends keyof ChangeRequestCreate>(key: K, value: ChangeRequestCreate[K]) =>
    setForm((f) => ({ ...f, [key]: value }))
  const multi = (e: React.ChangeEvent<HTMLSelectElement>) =>
    Array.from(e.target.selectedOptions).map((o) => o.value)

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setSubmittedId(null)
    submit.mutate(form, {
      onSuccess: (rec) => {
        setSubmittedId(rec.request_id)
        setForm(EMPTY)
      },
    })
  }

  return (
    <StandardCard
      title="Access Change Requests"
      subtitle="Record a request to grant, revoke or modify access"
      icon={<PenTool size={20} />}
    >
      <div className="space-y-6">
        <NotImplementedNote>
          {requests.data?.workflow_note ??
            'Requests are recorded only. Approval routing, notifications and role changes are not yet implemented.'}
        </NotImplementedNote>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
          <form onSubmit={onSubmit} className="space-y-4" aria-label="Change request form">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className={labelClass} htmlFor="cr-name">Your name</label>
                <input id="cr-name" className={inputClass} required value={form.requester_name}
                  onChange={(e) => set('requester_name', e.target.value)} />
              </div>
              <div>
                <label className={labelClass} htmlFor="cr-email">Your email</label>
                <input id="cr-email" type="email" className={inputClass} required value={form.requester_email}
                  onChange={(e) => set('requester_email', e.target.value)} />
              </div>
            </div>
            <div>
              <label className={labelClass} htmlFor="cr-manager">Manager name</label>
              <input id="cr-manager" className={inputClass} required value={form.manager_name}
                onChange={(e) => set('manager_name', e.target.value)} />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <Select label="Change type" aria-label="Change type" value={form.change_type}
                onChange={(e) => set('change_type', e.target.value as ChangeRequestCreate['change_type'])}
                options={[
                  { label: 'Grant access', value: 'GRANT' },
                  { label: 'Revoke access', value: 'REVOKE' },
                  { label: 'Modify access', value: 'MODIFY' },
                ]} />
              <Select label="Urgency" aria-label="Urgency" value={form.urgency} onChange={(e) => set('urgency', e.target.value)}
                options={[
                  { label: 'Normal', value: 'NORMAL' },
                  { label: 'Expedited (1-2 days)', value: 'EXPEDITED' },
                  { label: 'Emergency (same-day)', value: 'EMERGENCY' },
                ]} />
            </div>
            <div>
              <label className={labelClass} htmlFor="cr-user">User affected</label>
              <input id="cr-user" className={inputClass} required value={form.affected_user}
                onChange={(e) => set('affected_user', e.target.value)} />
            </div>
            {roles.error && <ErrorState message="Failed to load roles for selection" />}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className={labelClass} htmlFor="cr-grant">Roles to grant</label>
                <select id="cr-grant" multiple className={inputClass} value={form.roles_to_grant}
                  onChange={(e) => set('roles_to_grant', multi(e))}>
                  {roleOptions.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
              </div>
              <div>
                <label className={labelClass} htmlFor="cr-revoke">Roles to revoke</label>
                <select id="cr-revoke" multiple className={inputClass} value={form.roles_to_revoke}
                  onChange={(e) => set('roles_to_revoke', multi(e))}>
                  {roleOptions.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
              </div>
            </div>
            <div>
              <label className={labelClass} htmlFor="cr-just">Business justification (required)</label>
              <textarea id="cr-just" rows={4} className={inputClass} value={form.business_justification}
                onChange={(e) => set('business_justification', e.target.value)}
                placeholder="Explain why this change is needed..." />
            </div>
            <label className="flex items-center gap-2 text-sm dark:text-gray-300">
              <input type="checkbox" checked={form.request_sod_bypass}
                onChange={(e) => set('request_sod_bypass', e.target.checked)} />
              Request SoD compliance check bypass (emergency only)
            </label>
            {form.request_sod_bypass && (
              <p className="text-xs text-amber-600">SoD bypass requested - would require Security Officer approval.</p>
            )}
            <Button type="submit" className="w-full" isLoading={submit.isPending}>Submit Request</Button>
            {submit.isError && <ErrorState message={errorMessage(submit.error, 'Failed to record request')} />}
            {submittedId && (
              <p role="status" className="text-sm text-emerald-600">
                Request recorded as {submittedId} (status PENDING).
              </p>
            )}
          </form>

          <div className="space-y-4">
            <h4 className="text-[10px] font-bold text-gray-400 uppercase tracking-widest px-1">Recent Change Requests</h4>
            {requests.isLoading && <LoadingState />}
            {requests.error && <ErrorState message={errorMessage(requests.error, 'Failed to load change requests')} />}
            {requests.data && requests.data.items.length === 0 && <EmptyState message="No change requests recorded yet." />}
            {requests.data?.items.map((r) => (
              <div key={r.request_id}
                className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
                <div>
                  <p className="text-xs font-bold dark:text-white">
                    {String(r.payload.change_type)} · {String(r.payload.affected_user)}
                  </p>
                  <p className="text-[10px] text-gray-500">#{r.request_id} · {new Date(r.submitted_at).toLocaleString()}</p>
                </div>
                <span className="px-2 py-0.5 rounded-full text-[9px] font-black uppercase bg-amber-100 text-amber-700">
                  {r.status}
                </span>
              </div>
            ))}
            <NotImplementedNote>Approval metrics (approval time and rates) are not yet implemented.</NotImplementedNote>
          </div>
        </div>
      </div>
    </StandardCard>
  )
}

import { useState } from 'react'
import { Lock } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useBespokeRequests, useSubmitBespokeRequest } from '@/hooks/useTemplates'
import type { BespokeRequestCreate } from '@/types/templates'
import { DataTable, NotImplementedNote } from './shared'
import { errorMessage, inputClass, labelClass } from './utils'

const EMPTY: BespokeRequestCreate = {
  user_name: '',
  department: '',
  privilege_detail: '',
  business_justification: '',
  risk_level: 'MEDIUM',
  exposure: '',
  mitigation: '',
  expiration_days: 30,
  review_frequency: 'MONTHLY',
  business_owner: '',
  compliance_officer: '',
  ciso: '',
  business_owner_approved: false,
  compliance_officer_approved: false,
  ciso_approved: false,
}

export function BespokeApprovalsTab() {
  const requests = useBespokeRequests()
  const submit = useSubmitBespokeRequest()
  const [form, setForm] = useState<BespokeRequestCreate>(EMPTY)
  const [submittedId, setSubmittedId] = useState<string | null>(null)
  const set = <K extends keyof BespokeRequestCreate>(key: K, value: BespokeRequestCreate[K]) =>
    setForm((f) => ({ ...f, [key]: value }))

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

  const signoff = (
    label: string,
    nameKey: 'business_owner' | 'compliance_officer' | 'ciso',
    approvedKey: 'business_owner_approved' | 'compliance_officer_approved' | 'ciso_approved',
  ) => (
    <div className="space-y-2">
      <label className={labelClass} htmlFor={`bs-${nameKey}`}>{label}</label>
      <input id={`bs-${nameKey}`} className={inputClass} required value={form[nameKey]}
        onChange={(e) => set(nameKey, e.target.value)} />
      <label className="flex items-center gap-2 text-sm dark:text-gray-300">
        <input type="checkbox" checked={form[approvedKey]} onChange={(e) => set(approvedKey, e.target.checked)} />
        Approved
      </label>
    </div>
  )

  return (
    <StandardCard
      title="Bespoke Role Approval Form & Exceptions"
      subtitle="Record exception requests that require custom privileges"
      icon={<Lock size={20} />}
    >
      <div className="space-y-6">
        <NotImplementedNote>
          {requests.data?.workflow_note ??
            'Requests are recorded only. No bespoke role is created and no expiry enforcement runs.'}
        </NotImplementedNote>
        <form onSubmit={onSubmit} className="space-y-4" aria-label="Bespoke role request form">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className={labelClass} htmlFor="bs-user">User requiring exception</label>
              <input id="bs-user" className={inputClass} required value={form.user_name}
                onChange={(e) => set('user_name', e.target.value)} />
            </div>
            <div>
              <label className={labelClass} htmlFor="bs-dept">Department</label>
              <input id="bs-dept" className={inputClass} value={form.department}
                onChange={(e) => set('department', e.target.value)} />
            </div>
          </div>
          <div>
            <label className={labelClass} htmlFor="bs-priv">Custom privilege required</label>
            <textarea id="bs-priv" rows={3} className={inputClass} value={form.privilege_detail}
              onChange={(e) => set('privilege_detail', e.target.value)} />
          </div>
          <div>
            <label className={labelClass} htmlFor="bs-just">Business justification</label>
            <textarea id="bs-just" rows={3} className={inputClass} value={form.business_justification}
              onChange={(e) => set('business_justification', e.target.value)} />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Select label="Risk level" aria-label="Risk level" value={form.risk_level} onChange={(e) => set('risk_level', e.target.value)}
              options={['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'].map((v) => ({ label: v, value: v }))} />
            <div>
              <label className={labelClass} htmlFor="bs-exposure">Potential data exposure</label>
              <input id="bs-exposure" className={inputClass} value={form.exposure}
                onChange={(e) => set('exposure', e.target.value)} />
            </div>
          </div>
          <div>
            <label className={labelClass} htmlFor="bs-mit">Mitigation controls</label>
            <textarea id="bs-mit" rows={3} className={inputClass} value={form.mitigation}
              onChange={(e) => set('mitigation', e.target.value)} />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className={labelClass} htmlFor="bs-exp">Expiration (days, max 90)</label>
              <input id="bs-exp" type="number" min={1} max={90} className={inputClass} value={form.expiration_days}
                onChange={(e) => set('expiration_days', Number(e.target.value))} />
            </div>
            <Select label="Review frequency" aria-label="Review frequency" value={form.review_frequency}
              onChange={(e) => set('review_frequency', e.target.value)}
              options={[
                { label: 'Monthly', value: 'MONTHLY' },
                { label: 'Quarterly', value: 'QUARTERLY' },
                { label: 'Semi-annually', value: 'SEMI_ANNUALLY' },
              ]} />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {signoff('Business owner', 'business_owner', 'business_owner_approved')}
            {signoff('Compliance officer', 'compliance_officer', 'compliance_officer_approved')}
            {signoff('CISO', 'ciso', 'ciso_approved')}
          </div>
          <Button type="submit" isLoading={submit.isPending}>Submit Bespoke Role Request</Button>
          {submit.isError && <ErrorState message={errorMessage(submit.error, 'Failed to record request')} />}
          {submittedId && (
            <p role="status" className="text-sm text-emerald-600">
              Request recorded as {submittedId}. No role has been created.
            </p>
          )}
        </form>

        <h4 className="text-[10px] font-bold text-gray-400 uppercase tracking-widest px-1">Recorded Bespoke Requests</h4>
        {requests.isLoading && <LoadingState />}
        {requests.error && <ErrorState message={errorMessage(requests.error, 'Failed to load bespoke requests')} />}
        {requests.data && requests.data.items.length === 0 && <EmptyState message="No bespoke role requests recorded yet." />}
        {requests.data && requests.data.items.length > 0 && (
          <DataTable columns={['Request', 'User', 'Risk', 'Expires', 'Status']}>
            {requests.data.items.map((r) => (
              <tr key={r.request_id}>
                <td className="px-4 py-3 font-bold dark:text-white">{r.request_id}</td>
                <td className="px-4 py-3">{String(r.payload.user_name)}</td>
                <td className="px-4 py-3">{String(r.payload.risk_level)}</td>
                <td className="px-4 py-3">{String(r.payload.expires_on)}</td>
                <td className="px-4 py-3 text-[10px] font-bold">{r.status}</td>
              </tr>
            ))}
          </DataTable>
        )}
      </div>
    </StandardCard>
  )
}

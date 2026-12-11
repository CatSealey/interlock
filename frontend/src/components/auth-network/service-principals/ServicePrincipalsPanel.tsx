import { useState } from 'react'
import { KeyRound, RefreshCw, Plus, CheckCircle, AlertCircle } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Table } from '@/components/ui/Table'
import { Button } from '@/components/ui/Button'
import {
  useServicePrincipals,
  useRegisterServicePrincipal,
  useRotateKeyPair,
} from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState } from '../shared/QueryStates'

const ROTATION_COLORS: Record<string, string> = {
  CURRENT: 'bg-emerald-100 text-emerald-700',
  DUE_SOON: 'bg-amber-100 text-amber-700',
  OVERDUE: 'bg-rose-100 text-rose-700',
}

export function ServicePrincipalsPanel() {
  const { data: servicePrincipals = [], isLoading, error } = useServicePrincipals()
  const registerServicePrincipal = useRegisterServicePrincipal()
  const rotateKeyPair = useRotateKeyPair()
  const [showForm, setShowForm] = useState(false)
  const [accountId, setAccountId] = useState('')
  const [ownerEmail, setOwnerEmail] = useState('')
  const [authType, setAuthType] = useState('KEY_PAIR')
  const [rotatingId, setRotatingId] = useState<string | null>(null)
  const [publicKeyPem, setPublicKeyPem] = useState('')

  const onRegister = () => {
    if (!accountId.trim() || !ownerEmail.trim()) return
    registerServicePrincipal.mutate(
      { service_account_id: accountId.trim(), owner_email: ownerEmail.trim(), auth_type: authType },
      {
        onSuccess: () => {
          setShowForm(false)
          setAccountId('')
          setOwnerEmail('')
        },
      },
    )
  }

  const onRotate = () => {
    if (!rotatingId || !publicKeyPem.trim()) return
    rotateKeyPair.mutate(
      { accountId: rotatingId, request: { public_key_pem: publicKeyPem.trim() } },
      { onSuccess: () => { setRotatingId(null); setPublicKeyPem('') } },
    )
  }

  if (isLoading) return <LoadingState />
  if (error) return <ErrorState message="Failed to fetch service principals" />

  const columns = [
    { header: 'Service Account', accessorKey: 'service_account_id', className: 'font-bold text-slate-900 dark:text-white' },
    { header: 'Owner', accessorKey: 'owner_email', render: (value: string | null) => value || '—' },
    { header: 'Auth Type', accessorKey: 'auth_type', className: 'font-mono text-xs' },
    { header: 'Key Age (days)', accessorKey: 'key_age_days' },
    {
      header: 'Rotation Status',
      accessorKey: 'rotation_status',
      render: (value: string) => (
        <span className={`px-2 py-0.5 text-[10px] font-bold rounded-full uppercase ${ROTATION_COLORS[value] ?? 'bg-gray-100 text-gray-700'}`}>
          {value}
        </span>
      ),
    },
    {
      header: 'Secondary Key',
      accessorKey: 'has_secondary_key',
      render: (value: boolean) => (value ? 'Yes' : 'No'),
    },
    {
      header: 'Actions',
      accessorKey: 'service_account_id',
      render: (value: string) => (
        <Button variant="secondary" size="sm" icon={<RefreshCw size={14} />} onClick={() => setRotatingId(value)}>
          Rotate Key
        </Button>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-semibold">Service Principal Governance</h2>
          <p className="text-sm text-gray-500">Track ownership, authentication type, and RSA key rotation health.</p>
        </div>
        <Button variant="primary" icon={<Plus size={18} />} onClick={() => setShowForm((value) => !value)}>
          {showForm ? 'Close' : 'Register Service Principal'}
        </Button>
      </div>

      {showForm && (
        <div className="card space-y-4 bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5">
          <h3 className="font-semibold text-lg">Register Service Principal</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
              Service Account ID
              <input
                value={accountId}
                onChange={(event) => setAccountId(event.target.value)}
                placeholder="S_PROD_DEPLOY"
                className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
              />
            </label>
            <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
              Owner Email
              <input
                type="email"
                value={ownerEmail}
                onChange={(event) => setOwnerEmail(event.target.value)}
                placeholder="owner@example.com"
                className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
              />
            </label>
            <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
              Auth Type
              <select
                value={authType}
                onChange={(event) => setAuthType(event.target.value)}
                className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
              >
                <option value="KEY_PAIR">Key Pair</option>
                <option value="OAUTH">OAuth</option>
              </select>
            </label>
          </div>
          <div className="flex items-center justify-between gap-4 border-t border-slate-200 pt-4 dark:border-slate-700">
            <button
              onClick={onRegister}
              disabled={!accountId.trim() || !ownerEmail.trim() || registerServicePrincipal.isPending}
              className="rounded-lg bg-primary-600 px-5 py-2 font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:bg-slate-400"
            >
              {registerServicePrincipal.isPending ? 'Registering...' : 'Register'}
            </button>
            {registerServicePrincipal.isError && (
              <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300">
                <AlertCircle size={18} />Unable to register the service principal.
              </div>
            )}
          </div>
        </div>
      )}

      {rotatingId && (
        <div className="card space-y-4 bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5">
          <h3 className="font-semibold text-lg">Rotate Key Pair &mdash; {rotatingId}</h3>
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300 block">
            New Public Key (PEM)
            <textarea
              value={publicKeyPem}
              onChange={(event) => setPublicKeyPem(event.target.value)}
              rows={4}
              placeholder="-----BEGIN PUBLIC KEY-----..."
              className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-mono text-xs dark:border-slate-600 dark:bg-slate-800"
            />
          </label>
          <div className="flex items-center gap-3 border-t border-slate-200 pt-4 dark:border-slate-700">
            <button
              onClick={onRotate}
              disabled={!publicKeyPem.trim() || rotateKeyPair.isPending}
              className="rounded-lg bg-primary-600 px-5 py-2 font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:bg-slate-400"
            >
              {rotateKeyPair.isPending ? 'Rotating...' : 'Rotate Key'}
            </button>
            <button
              onClick={() => { setRotatingId(null); setPublicKeyPem('') }}
              className="rounded-lg border border-slate-300 px-5 py-2 font-medium text-slate-600 dark:border-slate-600 dark:text-slate-300"
            >
              Cancel
            </button>
            {rotateKeyPair.isSuccess && (
              <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300">
                <CheckCircle size={18} />Key rotated.
              </div>
            )}
            {rotateKeyPair.isError && (
              <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300">
                <AlertCircle size={18} />Rotation failed.
              </div>
            )}
          </div>
        </div>
      )}

      <StandardCard title="Service Principal Registry" icon={<KeyRound size={20} />} noPadding>
        <Table
          data={servicePrincipals}
          columns={columns}
          keyExtractor={(item) => item.service_account_id}
          emptyMessage="No service principals registered."
        />
      </StandardCard>
    </div>
  )
}

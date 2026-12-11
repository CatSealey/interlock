import { AlertTriangle, Key } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useCredentialHealth, useCredentialRoster } from '@/hooks/useCredentialGovernance'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import { Notice, errorMessage } from './shared'

const TYPE_LABELS: Record<string, string> = {
  RSA_KEY_PAIR: 'Key pair',
  PAT_TOKEN: 'API Token (PAT)',
  LOCAL_PASSWORD: 'Password',
}

function statusColor(status: string): string {
  const s = status.toUpperCase()
  if (s.includes('EXPIRED') || s.includes('OVERDUE')) return 'text-rose-500'
  if (s.includes('EXPIRING') || s.includes('WARN') || s.includes('DUE')) return 'text-amber-500'
  return 'text-emerald-500'
}

/** Credential roster, sourced from the existing Credential Governance API. */
export function CredentialsPanel() {
  const roster = useCredentialRoster()
  const health = useCredentialHealth()

  return (
    <StandardCard
      title="Credential Management"
      subtitle="Live credential inventory and rotation status"
      icon={<Key size={20} />}
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800 overflow-hidden">
          <h4 className="p-6 text-xs font-bold dark:text-white uppercase border-b border-gray-100 dark:border-gray-800">
            Active Credentials
          </h4>
          {roster.isLoading && <LoadingState />}
          {roster.error && <ErrorState message={errorMessage(roster.error)} />}
          {roster.data && roster.data.length === 0 && <EmptyState message="No credentials found." />}
          <div className="divide-y divide-gray-100 dark:divide-gray-800">
            {(roster.data ?? []).slice(0, 50).map((c) => (
              <div key={c.identifier} className="px-6 py-4 flex justify-between items-center">
                <div>
                  <p className="text-sm font-bold dark:text-white font-mono">{c.user_name}</p>
                  <p className="text-[10px] text-gray-400">
                    {TYPE_LABELS[c.credential_type] ?? c.credential_type}
                    {c.age_days != null ? ` · ${c.age_days}d old` : ''}
                    {c.days_until_expiry != null ? ` · ${c.days_until_expiry}d to expiry` : ''}
                  </p>
                </div>
                <span className={`text-[10px] font-black uppercase ${statusColor(c.rotation_status)}`}>
                  {c.rotation_status}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-6">
          {health.data && (
            <div className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800 space-y-2 text-xs">
              <h4 className="font-bold dark:text-white uppercase">Health</h4>
              <p className="dark:text-gray-300">Active key pairs: {health.data.active_key_pairs}</p>
              <p className="dark:text-gray-300">Overdue rotations: {health.data.overdue_key_rotations}</p>
              <p className="dark:text-gray-300">Expiring PATs: {health.data.expiring_pats}</p>
              <p className="dark:text-gray-300">Passwords without MFA: {health.data.password_users_without_mfa}</p>
            </div>
          )}
          {health.data && health.data.overdue_key_rotations > 0 && (
            <div className="p-4 bg-rose-50 dark:bg-rose-900/10 rounded-2xl border border-rose-100 dark:border-rose-900/30 flex gap-2 text-xs text-rose-800 dark:text-rose-400">
              <AlertTriangle size={16} />
              {health.data.overdue_key_rotations} key rotation(s) overdue.
            </div>
          )}
          <Notice>
            Integration secrets (Slack, dbt, Okta, ...) are not held by InterLock, so there is no
            integration-secret rotation here. Key-pair rotation is performed under User Management
            &gt; Credentials &amp; Tokens.
          </Notice>
        </div>
      </div>
    </StandardCard>
  )
}

import { useState } from 'react'
import { Key, Lock, RefreshCcw, ShieldAlert, Trash2 } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Table } from '@/components/ui/Table'
import { CredentialEntryModel } from '@/models/UserGovernance'
import {
  useCredentialHealth,
  useCredentialPolicy,
  useCredentialRoster,
  useEnforceRotationSchedule,
  useForcePasswordChange,
  usePasswordAudit,
  useRevokeExpiredPats,
} from '@/hooks/useCredentialGovernance'
import type { CredentialRosterEntry } from '@/types/user-governance'
import { KeyRotationWorkbench } from './KeyRotationWorkbench'
import { MetricStrip } from './shared/MetricStrip'
import type { Metric } from './shared/MetricStrip'
import { describeApiError } from '@/utils/apiError'

export default function CredentialsAndTokens() {
  const [selectedUser, setSelectedUser] = useState('')
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const { data: health, isLoading: healthLoading } = useCredentialHealth()
  const { data: roster, isLoading: rosterLoading } = useCredentialRoster()
  const { data: policy } = useCredentialPolicy()
  const { data: passwordAudit } = usePasswordAudit()
  const enforceSchedule = useEnforceRotationSchedule()
  const revokePats = useRevokeExpiredPats()
  const forcePasswordChange = useForcePasswordChange()

  const metrics: Metric[] = [
    { label: 'Active Key-Pairs', value: health?.active_key_pairs ?? 0 },
    {
      label: `Overdue (>${policy?.key_pair_max_age_days ?? 90}d)`,
      value: health?.overdue_key_rotations ?? 0,
      variant: (health?.overdue_key_rotations ?? 0) > 0 ? 'danger' : undefined,
      hint: 'ACTION',
    },
    { label: 'Active PATs', value: health?.active_pats ?? 0 },
    {
      label: 'Expiring PATs',
      value: health?.expiring_pats ?? 0,
      variant: (health?.expiring_pats ?? 0) > 0 ? 'warning' : undefined,
      hint: 'SOON',
    },
    { label: 'Password Users', value: health?.password_users ?? 0 },
    {
      label: 'No MFA',
      value: health?.password_users_without_mfa ?? 0,
      variant: (health?.password_users_without_mfa ?? 0) > 0 ? 'danger' : undefined,
      hint: 'CRITICAL',
    },
  ]

  const run = async (action: () => Promise<unknown>, successMessage: string) => {
    setFeedback(null)
    try {
      await action()
      setFeedback({ tone: 'ok', message: successMessage })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  return (
    <div className="space-y-8">
      <Card
        title="Credential & Token Health"
        subtitle={`Rotation compliance: ${health?.rotation_compliance_rate ?? 100}%`}
        icon={<Key size={20} />}
      >
        <MetricStrip
          metrics={metrics}
          isLoading={healthLoading}
          actions={
            <>
              <Button
                variant="outline"
                icon={<RefreshCcw size={16} />}
                isLoading={enforceSchedule.isPending}
                onClick={() =>
                  run(
                    () => enforceSchedule.mutateAsync(),
                    'Overdue key-pair owners have been flagged for rotation.',
                  )
                }
              >
                Enforce Key Rotation Schedule
              </Button>
              <Button
                variant="danger"
                icon={<Trash2 size={16} />}
                isLoading={revokePats.isPending}
                onClick={() =>
                  run(() => revokePats.mutateAsync(), 'Expired PATs revoked.')
                }
              >
                Revoke All Expired PATs
              </Button>
            </>
          }
        />
        {feedback && (
          <p
            className={`mt-4 text-xs font-bold ${
              feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
            }`}
          >
            {feedback.message}
          </p>
        )}
      </Card>

      <Card
        title="Credential & Token Roster"
        subtitle="Every key-pair, token and local password, riskiest first"
        icon={<ShieldAlert size={20} />}
        iconColor="text-amber-600"
        noPadding
      >
        <Table<CredentialRosterEntry>
          data={roster || []}
          keyExtractor={(entry) => entry.identifier}
          emptyMessage={rosterLoading ? 'Loading roster...' : 'No credentials found.'}
          columns={[
            {
              header: 'Identifier',
              accessorKey: 'user_name',
              render: (_value, entry) => (
                <button
                  type="button"
                  className="flex flex-col text-left"
                  onClick={() => setSelectedUser(entry.user_name)}
                >
                  <span className="font-bold dark:text-white">{entry.user_name}</span>
                  <span className="font-mono text-[10px] text-slate-500">
                    {new CredentialEntryModel(entry).shortFingerprint}
                  </span>
                </button>
              ),
            },
            {
              header: 'User Type',
              accessorKey: 'user_type',
              render: (value) => (
                <Badge variant="slate" size="sm">
                  {String(value)}
                </Badge>
              ),
            },
            {
              header: 'Credential',
              accessorKey: 'credential_type',
              render: (value) => (
                <span className="text-xs font-bold text-slate-600 dark:text-slate-300">
                  {String(value).replace(/_/g, ' ')}
                </span>
              ),
            },
            {
              header: 'Age / Lifespan',
              accessorKey: 'age_days',
              render: (_value, entry) => (
                <span className="text-xs text-slate-500">
                  {new CredentialEntryModel(entry).lifespanLabel}
                </span>
              ),
            },
            {
              header: 'Rotation',
              accessorKey: 'rotation_status',
              render: (_value, entry) => {
                const model = new CredentialEntryModel(entry)
                return (
                  <Badge variant={model.statusVariant} size="sm">
                    {entry.rotation_status.replace(/_/g, ' ')}
                  </Badge>
                )
              },
            },
            {
              header: 'Risk',
              accessorKey: 'risk_severity',
              render: (_value, entry) => {
                const model = new CredentialEntryModel(entry)
                return (
                  <Badge variant={model.riskVariant} size="sm">
                    {entry.risk_severity}
                  </Badge>
                )
              },
            },
            {
              header: 'Actions',
              accessorKey: 'identifier',
              render: (_value, entry) => {
                const model = new CredentialEntryModel(entry)
                return (
                  <div className="flex gap-2">
                    {model.isKeyPair && (
                      <Button
                        variant="ghost"
                        size="sm"
                        icon={<RefreshCcw size={14} />}
                        onClick={() => setSelectedUser(entry.user_name)}
                      >
                        Rotate
                      </Button>
                    )}
                    {entry.credential_type === 'LOCAL_PASSWORD' && (
                      <Button
                        variant="ghost"
                        size="sm"
                        icon={<Lock size={14} />}
                        isLoading={forcePasswordChange.isPending}
                        onClick={() =>
                          run(
                            () => forcePasswordChange.mutateAsync(entry.user_name),
                            `${entry.user_name} must change their password at next login.`,
                          )
                        }
                      >
                        Force Change
                      </Button>
                    )}
                  </div>
                )
              },
            },
          ]}
        />
      </Card>

      {selectedUser ? (
        <KeyRotationWorkbench userName={selectedUser} />
      ) : (
        <Card
          title="Password Exposure & MFA Audit"
          subtitle="Accounts bypassing SSO with local passwords"
          icon={<Lock size={20} />}
          noPadding
        >
          <Table<CredentialRosterEntry>
            data={passwordAudit || []}
            keyExtractor={(entry) => entry.identifier}
            emptyMessage="No local-password accounts found."
            columns={[
              { header: 'User', accessorKey: 'user_name' },
              {
                header: 'Password Age',
                accessorKey: 'age_days',
                render: (value) => (value ? `${value} days` : 'unknown'),
              },
              {
                header: 'MFA',
                accessorKey: 'has_mfa',
                render: (value) => (
                  <Badge variant={value ? 'success' : 'danger'} size="sm">
                    {value ? 'ENABLED' : 'MISSING'}
                  </Badge>
                ),
              },
              {
                header: 'Risk',
                accessorKey: 'risk_severity',
                render: (_value, entry) => (
                  <Badge variant={new CredentialEntryModel(entry).riskVariant} size="sm">
                    {entry.risk_severity}
                  </Badge>
                ),
              },
            ]}
          />
        </Card>
      )}
    </div>
  )
}

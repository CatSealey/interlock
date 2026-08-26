import { useMemo, useState } from 'react'
import { CalendarClock, GitBranch, ShieldAlert, ShieldCheck, XCircle } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import type { RBACRole } from '@/models/RBACRole'
import { SoDScreeningModel } from '@/models/UserGovernance'
import {
  useAssignRole,
  useRequestSoDException,
  useSoDScreening,
} from '@/hooks/useRoleAssignment'
import { describeApiError } from '@/utils/apiError'

interface RoleAssignmentWorkbenchProps {
  userName: string
  roles?: RBACRole[]
  rolesLoading: boolean
}

const EXPIRATION_OPTIONS = [
  { label: 'Permanent (no expiry)', value: '' },
  { label: '30 days', value: '30' },
  { label: '60 days', value: '60' },
  { label: '90 days', value: '90' },
]

/** Pre-assignment SoD screening, time-bound expiry and the exception path. */
export function RoleAssignmentWorkbench({
  userName,
  roles,
  rolesLoading,
}: RoleAssignmentWorkbenchProps) {
  const [proposedRole, setProposedRole] = useState('')
  const [expirationDays, setExpirationDays] = useState('')
  const [justification, setJustification] = useState('')
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const { data: screening, isFetching } = useSoDScreening(userName, proposedRole)
  const assignRole = useAssignRole()
  const requestException = useRequestSoDException()

  const model = useMemo(
    () => (screening ? new SoDScreeningModel(screening) : null),
    [screening],
  )

  const roleOptions = [
    { label: 'Select a role to grant...', value: '' },
    ...(roles?.map((role) => ({ label: role.name, value: role.name })) || []),
  ]

  const handleAssign = async () => {
    setFeedback(null)
    try {
      const result = await assignRole.mutateAsync({
        user_name: userName,
        role_name: proposedRole,
        justification: justification || undefined,
        expiration_days: expirationDays ? Number(expirationDays) : undefined,
      })
      setFeedback({
        tone: 'ok',
        message: result.expiration_date
          ? `Granted ${result.role_name} until ${result.expiration_date.slice(0, 10)}.`
          : `Granted ${result.role_name}.`,
      })
      setProposedRole('')
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  const handleRequestException = async () => {
    setFeedback(null)
    if (!justification) {
      setFeedback({ tone: 'error', message: 'A written justification is mandatory.' })
      return
    }
    try {
      const exception = await requestException.mutateAsync({
        user_name: userName,
        role_name: proposedRole,
        justification,
        expiration_days: expirationDays ? Number(expirationDays) : undefined,
      })
      setFeedback({
        tone: 'ok',
        message: `Exception ${exception.exception_id.slice(0, 8)} submitted for dual approval.`,
      })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  return (
    <Card
      title="Role Assignment & SoD Pre-Screener"
      subtitle={`Target user: ${userName}`}
      icon={<ShieldCheck size={20} />}
      extra={
        model && (
          <Badge variant={model.severityVariant} size="sm">
            {model.statusLabel}
          </Badge>
        )
      }
    >
      <div className="space-y-6">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Select
            label="Role to Grant"
            options={roleOptions}
            value={proposedRole}
            disabled={rolesLoading}
            onChange={(event) => setProposedRole(event.target.value)}
          />
          <Select
            label="Access Expiration"
            options={EXPIRATION_OPTIONS}
            value={expirationDays}
            icon={<CalendarClock size={16} />}
            onChange={(event) => setExpirationDays(event.target.value)}
          />
        </div>

        <Input
          label="Justification"
          placeholder="Ticket reference or business reason"
          value={justification}
          onChange={(event) => setJustification(event.target.value)}
        />

        {proposedRole && isFetching && (
          <p className="text-xs font-black uppercase tracking-widest text-slate-400">
            Screening against the SoD matrix...
          </p>
        )}

        {model && !isFetching && (
          <div className="space-y-4">
            <div className="flex flex-wrap gap-3 text-[10px] font-black uppercase tracking-widest text-slate-500">
              <span>Direct roles: {screening?.direct_roles.length ?? 0}</span>
              <span>Inherited: {screening?.inherited_roles.length ?? 0}</span>
              <span>Effective: {model.effectiveRoleCount}</span>
            </div>

            {model.hasCircularDependency && (
              <div className="rounded-2xl border border-rose-100 bg-rose-50/60 p-4 dark:border-rose-900/30 dark:bg-rose-900/10">
                <p className="mb-1 flex items-center gap-2 text-xs font-black uppercase tracking-widest text-rose-700 dark:text-rose-300">
                  <GitBranch size={14} /> Circular role dependency
                </p>
                <p className="font-mono text-xs text-rose-700 dark:text-rose-300">
                  {model.circularPath}
                </p>
              </div>
            )}

            {model.conflicts.map((conflict) => (
              <div
                key={`${conflict.rule_id}-${conflict.conflicting_role}`}
                className="space-y-2 rounded-2xl border border-rose-100 bg-rose-50/60 p-4 dark:border-rose-900/30 dark:bg-rose-900/10"
              >
                <div className="flex items-center justify-between">
                  <p className="flex items-center gap-2 text-xs font-black uppercase tracking-widest text-rose-700 dark:text-rose-300">
                    <ShieldAlert size={14} /> SoD conflict detected
                  </p>
                  <Badge variant="danger" size="sm">
                    {conflict.severity}
                  </Badge>
                </div>
                <p className="text-sm text-rose-800 dark:text-rose-300">
                  Rule <span className="font-mono">{conflict.rule_id}</span>: user already holds{' '}
                  <span className="font-bold">{conflict.conflicting_role}</span>
                  {conflict.is_inherited ? ' (inherited)' : ' (direct grant)'}.
                </p>
                {conflict.is_inherited && conflict.inheritance_path.length > 0 && (
                  <p className="font-mono text-[10px] text-rose-600 dark:text-rose-400">
                    {conflict.inheritance_path.join(' -> ')}
                  </p>
                )}
                {conflict.risk_impact && (
                  <p className="text-xs text-rose-700 dark:text-rose-400">
                    Risk impact: {conflict.risk_impact}
                  </p>
                )}
              </div>
            ))}

            {model.alternativeRoles.length > 0 && !model.isCompliant && (
              <div className="rounded-2xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
                <p className="mb-2 text-[10px] font-black uppercase tracking-widest text-slate-500">
                  Non-conflicting alternatives
                </p>
                <div className="flex flex-wrap gap-2">
                  {model.alternativeRoles.map((role) => (
                    <button
                      key={role}
                      type="button"
                      onClick={() => setProposedRole(role)}
                      className="rounded-lg border border-slate-200 px-2 py-1 text-xs font-bold text-slate-600 transition-colors hover:border-primary-500 dark:border-slate-700 dark:text-slate-300"
                    >
                      {role}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {feedback && (
          <p
            className={`text-xs font-bold ${
              feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
            }`}
          >
            {feedback.message}
          </p>
        )}

        <div className="flex flex-col gap-3 sm:flex-row">
          <Button
            variant="primary"
            className="flex-1"
            disabled={!proposedRole || (!!model && !model.isCompliant)}
            isLoading={assignRole.isPending}
            onClick={handleAssign}
          >
            Assign Role
          </Button>
          <Button
            variant="warning"
            className="flex-1"
            disabled={!proposedRole || !model || model.isCompliant}
            isLoading={requestException.isPending}
            icon={<ShieldAlert size={16} />}
            onClick={handleRequestException}
          >
            Request SoD Exception
          </Button>
          <Button
            variant="ghost"
            icon={<XCircle size={16} />}
            onClick={() => {
              setProposedRole('')
              setJustification('')
              setFeedback(null)
            }}
          >
            Cancel
          </Button>
        </div>
      </div>
    </Card>
  )
}

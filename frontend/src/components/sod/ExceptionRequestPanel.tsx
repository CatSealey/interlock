import { useMemo, useState } from 'react'
import { Plus, Shield, Unlock } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { StandardCard } from '@/components/ui/StandardCard'
import { useUsers } from '@/hooks/useUser'
import { useRequestSoDException, useSoDExceptions } from '@/hooks/useRoleAssignment'
import { describeApiError } from '@/utils/apiError'
import type { SoDConstraint } from '@/types/sod'
import { classifyException, DURATION_OPTIONS, isActiveException } from './exceptionStatus'

interface ExceptionRequestPanelProps {
  constraints: SoDConstraint[]
}

/** Request form plus the list of live (pending or approved, unexpired) exceptions. */
export function ExceptionRequestPanel({ constraints }: ExceptionRequestPanelProps) {
  const { data: users = [] } = useUsers()
  const { data: exceptions = [], isLoading, error } = useSoDExceptions()
  const request = useRequestSoDException()

  const [userName, setUserName] = useState('')
  const [rule, setRule] = useState('')
  const [role, setRole] = useState('')
  const [justification, setJustification] = useState('')
  const [days, setDays] = useState('30')
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(null)

  const selectedRule = constraints.find((c) => c.constraint_name === rule)
  const roleOptions = useMemo(
    () =>
      selectedRule
        ? [selectedRule.role_or_function_a, selectedRule.role_or_function_b].map((r) => ({
            label: r,
            value: r,
          }))
        : [],
    [selectedRule],
  )

  const active = exceptions.filter((e) => isActiveException(e))
  const canSubmit = !!userName && !!role && justification.trim().length > 0

  const submit = async () => {
    setFeedback(null)
    try {
      const created = await request.mutateAsync({
        user_name: userName,
        role_name: role,
        justification: justification.trim(),
        expiration_days: Number(days),
      })
      setFeedback({
        tone: 'ok',
        message: `Exception ${created.status.replace(/_/g, ' ').toLowerCase()} for ${created.user_name} on rule ${created.conflict_rule_id}.`,
      })
      setJustification('')
    } catch (err) {
      // The API refuses when the grant would not actually conflict; show its reason.
      setFeedback({ tone: 'error', message: describeApiError(err) })
    }
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <StandardCard title="Request New Exception" icon={<Plus size={20} />}>
        <div className="space-y-4">
          <p className="text-xs text-gray-500">
            Choose the user and the conflict rule, then the role of that rule being requested. The
            request needs department head and compliance sign-off before it can be used.
          </p>
          <Select
            aria-label="User"
            label="User"
            value={userName}
            onChange={(e) => setUserName(e.target.value)}
            options={[
              { label: 'Select a user...', value: '' },
              ...users.map((u) => ({ label: u.userName, value: u.userName })),
            ]}
          />
          <Select
            aria-label="Conflict rule"
            label="Conflict rule"
            value={rule}
            onChange={(e) => {
              setRule(e.target.value)
              setRole('')
            }}
            options={[
              { label: constraints.length ? 'Select a rule...' : 'No conflict rules defined', value: '' },
              ...constraints.map((c) => ({
                label: `${c.constraint_name} (${c.role_or_function_a} / ${c.role_or_function_b})`,
                value: c.constraint_name,
              })),
            ]}
          />
          <Select
            aria-label="Role requested"
            label="Role requested"
            value={role}
            disabled={!selectedRule}
            onChange={(e) => setRole(e.target.value)}
            options={[{ label: 'Select a role...', value: '' }, ...roleOptions]}
          />
          <Select
            aria-label="Duration"
            label="Duration"
            value={days}
            onChange={(e) => setDays(e.target.value)}
            options={DURATION_OPTIONS}
          />
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
              Justification
            </label>
            <textarea
              aria-label="Justification"
              value={justification}
              onChange={(e) => setJustification(e.target.value)}
              rows={3}
              placeholder="Business reason and ticket reference"
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2 text-sm outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-white"
            />
          </div>
          {feedback && (
            <p
              role={feedback.tone === 'error' ? 'alert' : 'status'}
              className={`text-xs font-bold ${feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'}`}
            >
              {feedback.message}
            </p>
          )}
          <Button
            variant="primary"
            className="w-full"
            disabled={!canSubmit}
            isLoading={request.isPending}
            onClick={submit}
          >
            Submit Exception Request
          </Button>
        </div>
      </StandardCard>

      <StandardCard title="Active Exceptions" icon={<Unlock size={20} />}>
        {error ? (
          <p role="alert" className="text-sm text-rose-600 font-medium">
            Could not load exceptions: {describeApiError(error)}
          </p>
        ) : isLoading ? (
          <p className="text-sm text-gray-500">Loading exceptions...</p>
        ) : active.length === 0 ? (
          <div className="flex flex-col items-center py-12 text-gray-400">
            <Shield size={40} className="mb-3 opacity-20" />
            <p className="font-bold">No active exceptions</p>
          </div>
        ) : (
          <div className="space-y-3">
            {active.map((ex) => (
              <div
                key={ex.exception_id}
                className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-100 dark:border-amber-800/50"
              >
                <div className="flex justify-between items-start mb-2">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-amber-700 dark:text-amber-400">{ex.user_name}</span>
                    <span className="text-[10px] bg-amber-200 dark:bg-amber-800 text-amber-800 dark:text-amber-200 px-1.5 py-0.5 rounded font-bold uppercase">
                      {ex.role_name}
                    </span>
                  </div>
                  <Badge
                    size="sm"
                    variant={classifyException(ex) === 'APPROVED' ? 'success' : 'warning'}
                  >
                    {ex.status.replace(/_/g, ' ')}
                  </Badge>
                </div>
                <p className="text-xs text-amber-800/70 dark:text-amber-400/70 italic">
                  "{ex.justification}"
                </p>
                <p className="text-[10px] font-mono text-amber-600 mt-1">
                  Rule {ex.conflict_rule_id}
                  {ex.expiration_date ? ` - expires ${ex.expiration_date.slice(0, 10)}` : ' - no expiry'}
                </p>
              </div>
            ))}
          </div>
        )}
      </StandardCard>
    </div>
  )
}

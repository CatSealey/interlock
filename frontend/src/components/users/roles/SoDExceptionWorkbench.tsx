import { useState } from 'react'
import { CalendarClock, Gavel, Timer } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Table } from '@/components/ui/Table'
import { SoDExceptionModel } from '@/models/UserGovernance'
import {
  useApproveSoDException,
  useAssignRole,
  useRejectSoDException,
  useRevokeExpiredAssignments,
  useSoDExceptions,
  useTimeBoundAssignments,
} from '@/hooks/useRoleAssignment'
import type { SoDException, TimeBoundAssignment } from '@/types/user-governance'
import { describeApiError } from '@/utils/apiError'

interface SoDExceptionWorkbenchProps {
  userName?: string
}

/** Dual-approval exception queue plus the time-bound expiration monitor. */
export function SoDExceptionWorkbench({ userName }: SoDExceptionWorkbenchProps) {
  const { data: exceptions, isLoading } = useSoDExceptions(userName)
  const { data: assignments } = useTimeBoundAssignments(userName)
  const approve = useApproveSoDException()
  const reject = useRejectSoDException()
  const assignRole = useAssignRole()
  const revokeExpired = useRevokeExpiredAssignments()
  const [approver, setApprover] = useState('')
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const requireApprover = (): boolean => {
    if (!approver) {
      setFeedback({ tone: 'error', message: 'Enter the approver identity first.' })
      return false
    }
    setFeedback(null)
    return true
  }

  const handleApprove = async (
    exception: SoDException,
    approverRole: 'DEPARTMENT_HEAD' | 'COMPLIANCE_OFFICER',
  ) => {
    if (!requireApprover()) return
    try {
      const updated = await approve.mutateAsync({
        exceptionId: exception.exception_id,
        approver,
        approverRole,
      })
      setFeedback({ tone: 'ok', message: `Exception is now ${updated.status}.` })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  const handleReject = async (exception: SoDException) => {
    if (!requireApprover()) return
    try {
      await reject.mutateAsync({
        exceptionId: exception.exception_id,
        approver,
        reason: 'Rejected in the SoD exception workbench',
      })
      setFeedback({ tone: 'ok', message: 'Exception rejected.' })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  const handleExecute = async (exception: SoDException) => {
    setFeedback(null)
    try {
      await assignRole.mutateAsync({
        user_name: exception.user_name,
        role_name: exception.role_name,
        justification: exception.justification,
        override_exception_id: exception.exception_id,
      })
      setFeedback({
        tone: 'ok',
        message: `Granted ${exception.role_name} under the approved exception.`,
      })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  return (
    <div className="space-y-6">
      <Card
        title="SoD Exception Workbench"
        subtitle="Department head and compliance officer dual approval"
        icon={<Gavel size={20} />}
        iconColor="text-amber-600"
        noPadding
        extra={
          <div className="w-56">
            <Input
              placeholder="Approver identity"
              value={approver}
              onChange={(event) => setApprover(event.target.value)}
            />
          </div>
        }
      >
        {feedback && (
          <p
            className={`px-6 pt-4 text-xs font-bold ${
              feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
            }`}
          >
            {feedback.message}
          </p>
        )}
        <Table<SoDException>
          data={exceptions || []}
          keyExtractor={(exception) => exception.exception_id}
          emptyMessage={isLoading ? 'Loading exceptions...' : 'No exception requests raised.'}
          columns={[
            {
              header: 'User / Role',
              accessorKey: 'user_name',
              render: (_value, exception) => (
                <div className="flex flex-col">
                  <span className="font-bold dark:text-white">{exception.user_name}</span>
                  <span className="text-[10px] text-slate-500">{exception.role_name}</span>
                </div>
              ),
            },
            {
              header: 'Rule',
              accessorKey: 'conflict_rule_id',
              render: (value, exception) => (
                <div className="flex flex-col">
                  <span className="font-mono text-xs">{String(value)}</span>
                  <Badge variant="danger" size="sm">
                    {exception.severity}
                  </Badge>
                </div>
              ),
            },
            {
              header: 'Approvals',
              accessorKey: 'status',
              render: (_value, exception) => {
                const model = new SoDExceptionModel(exception)
                return (
                  <div className="flex flex-col gap-1">
                    <Badge variant={model.statusVariant} size="sm">
                      {exception.status.replace(/_/g, ' ')}
                    </Badge>
                    <span className="text-[10px] text-slate-500">
                      {model.approvalCount}/2 signed off
                    </span>
                  </div>
                )
              },
            },
            {
              header: 'Actions',
              accessorKey: 'exception_id',
              render: (_value, exception) => {
                const model = new SoDExceptionModel(exception)
                return (
                  <div className="flex flex-wrap gap-2">
                    {model.awaitingDepartmentHead && (
                      <Button
                        variant="ghost"
                        size="sm"
                        isLoading={approve.isPending}
                        onClick={() => handleApprove(exception, 'DEPARTMENT_HEAD')}
                      >
                        Dept Head
                      </Button>
                    )}
                    {model.awaitingCompliance && (
                      <Button
                        variant="ghost"
                        size="sm"
                        isLoading={approve.isPending}
                        onClick={() => handleApprove(exception, 'COMPLIANCE_OFFICER')}
                      >
                        Compliance
                      </Button>
                    )}
                    {model.isApproved && exception.status !== 'EXECUTED' && (
                      <Button
                        variant="primary"
                        size="sm"
                        isLoading={assignRole.isPending}
                        onClick={() => handleExecute(exception)}
                      >
                        Execute Grant
                      </Button>
                    )}
                    {!model.isRejected && (
                      <Button
                        variant="ghost"
                        size="sm"
                        className="text-rose-500"
                        isLoading={reject.isPending}
                        onClick={() => handleReject(exception)}
                      >
                        Reject
                      </Button>
                    )}
                  </div>
                )
              },
            },
          ]}
        />
      </Card>

      <Card
        title="Time-Bound Access Monitor"
        subtitle="Temporary grants and their auto-revocation dates"
        icon={<Timer size={20} />}
        noPadding
        extra={
          <Button
            variant="ghost"
            size="sm"
            icon={<CalendarClock size={14} />}
            isLoading={revokeExpired.isPending}
            onClick={() => revokeExpired.mutate()}
          >
            Revoke Expired
          </Button>
        }
      >
        <Table<TimeBoundAssignment>
          data={assignments || []}
          keyExtractor={(assignment) =>
            assignment.binding_id || `${assignment.role_name}:${assignment.user_name}`
          }
          emptyMessage="No time-bound assignments recorded."
          columns={[
            { header: 'User', accessorKey: 'user_name' },
            { header: 'Role', accessorKey: 'role_name' },
            {
              header: 'Expires',
              accessorKey: 'expiration_date',
              render: (value) => String(value).slice(0, 10),
            },
            {
              header: 'Remaining',
              accessorKey: 'days_remaining',
              render: (value) => {
                const days = Number(value)
                return (
                  <Badge
                    variant={days < 0 ? 'danger' : days <= 7 ? 'warning' : 'success'}
                    size="sm"
                  >
                    {days < 0 ? 'EXPIRED' : `${days}d`}
                  </Badge>
                )
              },
            },
          ]}
        />
      </Card>
    </div>
  )
}

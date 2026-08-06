import { AlertTriangle, CheckCircle2, Lock, Play } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { OffboardingCaseModel } from '@/models/UserGovernance'
import type { OffboardingCase } from '@/types/user-governance'

interface OffboardingStagePipelineProps {
  offboardingCase: OffboardingCase
  onExecuteStep: (stepId: string) => void
  onExecutePipeline: () => void
  isExecuting: boolean
  activeStepId?: string
}

const STATUS_META: Record<
  string,
  { variant: 'success' | 'warning' | 'danger' | 'slate'; label: string }
> = {
  COMPLETED: { variant: 'success', label: 'COMPLETED' },
  FAILED: { variant: 'danger', label: 'FAILED' },
  LOCKED: { variant: 'slate', label: 'LOCKED' },
  PENDING: { variant: 'warning', label: 'PENDING' },
}

/** The staged remediation pipeline: soft-lock, revoke, reassign, purge. */
export function OffboardingStagePipeline({
  offboardingCase,
  onExecuteStep,
  onExecutePipeline,
  isExecuting,
  activeStepId,
}: OffboardingStagePipelineProps) {
  const model = new OffboardingCaseModel(offboardingCase)
  const graceDays = model.graceDaysRemaining

  return (
    <Card
      title="Staged Offboarding Execution"
      subtitle={`Stage: ${offboardingCase.stage.replace(/_/g, ' ')} - ${model.progressPercent}% complete`}
      icon={<Play size={20} />}
      iconColor="text-rose-600"
      extra={
        <Badge variant={model.stageVariant} size="sm">
          {offboardingCase.stage.replace(/_/g, ' ')}
        </Badge>
      }
    >
      <div className="space-y-4">
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-900">
          <div
            className="h-full bg-rose-500 transition-all duration-500"
            style={{ width: `${model.progressPercent}%` }}
          />
        </div>

        {offboardingCase.steps.map((step, index) => {
          const meta = STATUS_META[step.status] || STATUS_META.PENDING
          const isLocked = step.status === 'LOCKED'
          return (
            <div
              key={step.step_id}
              className="flex flex-col gap-3 rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900 sm:flex-row sm:items-center sm:justify-between"
            >
              <div className="flex items-start gap-3">
                <span className="text-xs font-black text-slate-400">
                  {String(index + 1).padStart(2, '0')}
                </span>
                <div>
                  <p className="text-sm font-bold dark:text-white">{step.label}</p>
                  {step.executed_at && (
                    <p className="text-[10px] text-slate-500">
                      Executed {step.executed_at.slice(0, 19).replace('T', ' ')}
                    </p>
                  )}
                  {step.error && (
                    <p className="text-[10px] font-bold text-rose-600">{step.error}</p>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Badge variant={meta.variant} size="sm">
                  {meta.label}
                </Badge>
                {step.status === 'COMPLETED' ? (
                  <CheckCircle2 size={18} className="text-emerald-500" />
                ) : isLocked ? (
                  <Lock size={18} className="text-slate-400" />
                ) : (
                  <Button
                    variant="outline"
                    size="sm"
                    isLoading={isExecuting && activeStepId === step.step_id}
                    onClick={() => onExecuteStep(step.step_id)}
                  >
                    Execute
                  </Button>
                )}
              </div>
            </div>
          )
        })}

        {offboardingCase.is_shared_service_account && (
          <div className="flex items-start gap-3 rounded-xl border border-amber-100 bg-amber-50/60 p-4 text-xs font-medium text-amber-800 dark:border-amber-900/30 dark:bg-amber-900/10 dark:text-amber-300">
            <AlertTriangle size={16} className="mt-0.5 shrink-0" />
            Hard deletion is blocked: this account is registered as a shared service account.
            {offboardingCase.application_owner
              ? ` Alert the application owner (${offboardingCase.application_owner}) before decommissioning.`
              : ' Register an application owner before decommissioning.'}
          </div>
        )}

        {graceDays !== null && graceDays > 0 && (
          <p className="text-xs font-bold uppercase tracking-widest text-slate-400">
            Grace period: {graceDays} day(s) remaining before the hard purge unlocks
          </p>
        )}

        <Button
          variant="danger"
          className="w-full"
          isLoading={isExecuting && !activeStepId}
          onClick={onExecutePipeline}
        >
          Execute Full Remediation Pipeline
        </Button>
      </div>
    </Card>
  )
}

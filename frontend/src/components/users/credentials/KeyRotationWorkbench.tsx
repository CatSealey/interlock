import { useState } from 'react'
import { CheckCircle2, KeyRound, RefreshCcw, ShieldCheck } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import {
  useCompleteKeyRotation,
  useKeyRotation,
  useStageSecondaryKey,
  useVerifySecondaryKey,
} from '@/hooks/useCredentialGovernance'
import { describeApiError } from '@/utils/apiError'

interface KeyRotationWorkbenchProps {
  userName: string
}

const STAGE_ORDER = ['NOT_STARTED', 'SECONDARY_STAGED', 'SECONDARY_VERIFIED', 'COMPLETED']

interface RotationStep {
  label: string
  requiredStage: string
}

const STEPS: RotationStep[] = [
  { label: 'Stage the new key as RSA_PUBLIC_KEY_2', requiredStage: 'SECONDARY_STAGED' },
  { label: 'Update client credentials and verify', requiredStage: 'SECONDARY_VERIFIED' },
  { label: 'Promote key 2 and revoke the primary key', requiredStage: 'COMPLETED' },
]

/** Zero-downtime dual key-pair rotation: stage, verify, promote. */
export function KeyRotationWorkbench({ userName }: KeyRotationWorkbenchProps) {
  const { data: rotation } = useKeyRotation(userName)
  const stageKey = useStageSecondaryKey()
  const verifyKey = useVerifySecondaryKey()
  const completeRotation = useCompleteKeyRotation()
  const [publicKey, setPublicKey] = useState('')
  const [clientApplication, setClientApplication] = useState('')
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const stage = rotation?.stage || 'NOT_STARTED'
  const stageIndex = STAGE_ORDER.indexOf(stage)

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
    <Card
      title="Zero-Downtime Key Rotation"
      subtitle={`Selected: ${userName}`}
      icon={<KeyRound size={20} />}
      extra={
        <Badge variant={stage === 'COMPLETED' ? 'success' : 'warning'} size="sm">
          {stage.replace(/_/g, ' ')}
        </Badge>
      }
    >
      <div className="space-y-6">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
            <p className="mb-1 text-[10px] font-black uppercase tracking-widest text-slate-500">
              RSA Public Key 1 (Active)
            </p>
            <p className="break-all font-mono text-xs dark:text-white">
              {rotation?.primary_fingerprint || 'not recorded'}
            </p>
          </div>
          <div className="rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
            <p className="mb-1 text-[10px] font-black uppercase tracking-widest text-slate-500">
              RSA Public Key 2 (Staging)
            </p>
            <p className="break-all font-mono text-xs dark:text-white">
              {rotation?.secondary_fingerprint || 'none staged'}
            </p>
          </div>
        </div>

        <div className="space-y-3">
          {STEPS.map((step, index) => {
            const complete = stageIndex >= STAGE_ORDER.indexOf(step.requiredStage)
            return (
              <div
                key={step.label}
                className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-900"
              >
                <span className="text-sm font-bold dark:text-white">
                  Step {index + 1}: {step.label}
                </span>
                {complete ? (
                  <CheckCircle2 size={18} className="text-emerald-500" />
                ) : (
                  <Badge variant="warning" size="sm">
                    PENDING
                  </Badge>
                )}
              </div>
            )
          })}
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Input
            label="New RSA Public Key"
            placeholder="MIIBIjANBgkqhkiG9w0BAQ..."
            value={publicKey}
            onChange={(event) => setPublicKey(event.target.value)}
          />
          <Input
            label="Client Application"
            placeholder="dbt Cloud"
            value={clientApplication}
            onChange={(event) => setClientApplication(event.target.value)}
          />
        </div>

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
            icon={<RefreshCcw size={16} />}
            isLoading={stageKey.isPending}
            disabled={!publicKey}
            onClick={() =>
              run(
                () =>
                  stageKey.mutateAsync({
                    userName,
                    payload: {
                      public_key: publicKey,
                      client_application: clientApplication || undefined,
                    },
                  }),
                'Secondary key staged - update the client credentials next.',
              )
            }
          >
            Stage Secondary Key
          </Button>
          <Button
            variant="outline"
            className="flex-1"
            icon={<ShieldCheck size={16} />}
            isLoading={verifyKey.isPending}
            disabled={stage === 'NOT_STARTED'}
            onClick={() =>
              run(
                () => verifyKey.mutateAsync(userName),
                'Secondary key verified - safe to revoke the primary key.',
              )
            }
          >
            Test Secondary Key
          </Button>
          <Button
            variant="danger"
            className="flex-1"
            isLoading={completeRotation.isPending}
            disabled={stage !== 'SECONDARY_VERIFIED'}
            onClick={() =>
              run(
                () => completeRotation.mutateAsync(userName),
                'Rotation complete - the superseded key is revoked.',
              )
            }
          >
            Complete Key Rotation
          </Button>
        </div>
      </div>
    </Card>
  )
}

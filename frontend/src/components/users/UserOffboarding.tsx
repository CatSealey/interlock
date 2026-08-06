import { useMemo, useState } from 'react'
import { FileCheck2, UserMinus, Users } from 'lucide-react'
import { useUsers } from '@/hooks/useUser'
import { useRoles } from '@/hooks/useRBAC'
import { useProviderName } from '@/hooks/useProvider'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import {
  useExecuteOffboardingPipeline,
  useExecuteOffboardingStep,
  useOffboardingCase,
  useOffboardingCertificate,
  useOffboardingQueue,
  useOpenOffboardingCase,
} from '@/hooks/useOffboardingLifecycle'
import { SCIMManagedUserWarning } from './SCIMManagedUserWarning'
import { OffboardingImpactAssessment } from './OffboardingImpactAssessment'
import { OffboardingStagePipeline } from './OffboardingStagePipeline'
import { OwnedObjectTransfer } from './OwnedObjectTransfer'
import { SelectionPrompt } from './shared/SelectionPrompt'
import { describeApiError } from '@/utils/apiError'

const DEPARTURE_REASONS = [
  { label: 'Voluntary Resignation', value: 'Voluntary resignation' },
  { label: 'Termination', value: 'Termination' },
  { label: 'Internal Transfer', value: 'Internal transfer' },
  { label: 'Contract Ended', value: 'Contract ended' },
  { label: 'Service Decommissioned', value: 'Service decommissioned' },
]

export default function UserOffboarding() {
  const providerName = useProviderName()
  const [selectedUser, setSelectedUser] = useState('')
  const [reason, setReason] = useState(DEPARTURE_REASONS[0].value)
  const [idpDate, setIdpDate] = useState('')
  const [isSharedAccount, setIsSharedAccount] = useState(false)
  const [applicationOwner, setApplicationOwner] = useState('')
  const [offboardMode, setOffboardMode] = useState<'idp' | 'emergency'>('idp')
  const [activeStepId, setActiveStepId] = useState<string | undefined>()
  const [showCertificate, setShowCertificate] = useState(false)
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const { data: users, isLoading: usersLoading } = useUsers()
  const { data: roles, isLoading: rolesLoading } = useRoles()
  const { data: queue } = useOffboardingQueue()
  const { data: offboardingCase } = useOffboardingCase(selectedUser)
  const { data: certificate } = useOffboardingCertificate(selectedUser, showCertificate)
  const openCase = useOpenOffboardingCase()
  const executeStep = useExecuteOffboardingStep()
  const executePipeline = useExecuteOffboardingPipeline()

  const selectedUserData = useMemo(
    () => users?.find((user) => user.userName === selectedUser),
    [users, selectedUser],
  )
  const isSCIMManaged = selectedUserData?.isSCIMManaged || false

  const userOptions = [
    { label: 'SELECT TARGET USER...', value: '' },
    ...(users?.map((user) => ({ label: user.email || user.userName, value: user.userName })) ||
      []),
  ]

  const queuedNames = new Set((queue || []).map((entry) => entry.user_name))

  const handleOpenCase = async () => {
    if (!selectedUser) return
    setFeedback(null)
    try {
      await openCase.mutateAsync({
        user_name: selectedUser,
        reason,
        idp_deactivated_at: idpDate || undefined,
        is_shared_service_account: isSharedAccount,
        application_owner: applicationOwner || undefined,
      })
      setFeedback({ tone: 'ok', message: 'Offboarding case opened and objects scanned.' })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  const handleExecuteStep = async (stepId: string) => {
    setActiveStepId(stepId)
    setFeedback(null)
    try {
      await executeStep.mutateAsync({ userName: selectedUser, stepId })
      setFeedback({ tone: 'ok', message: `Step ${stepId.replace(/_/g, ' ')} completed.` })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    } finally {
      setActiveStepId(undefined)
    }
  }

  const handleExecutePipeline = async () => {
    setFeedback(null)
    try {
      await executePipeline.mutateAsync(selectedUser)
      setFeedback({ tone: 'ok', message: 'Remediation pipeline executed.' })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  const downloadCertificate = () => {
    if (!certificate) return
    const blob = new Blob([JSON.stringify(certificate, null, 2)], {
      type: 'application/json',
    })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `offboarding-certificate-${certificate.user_name}.json`
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-8">
      <Card
        title="Offboarding Queue & IdP Sync"
        subtitle={`Identities disabled in the IdP still requiring ${providerName} cleanup`}
        icon={<UserMinus size={20} />}
        iconColor="text-rose-600"
      >
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Select
              label="Target User"
              options={userOptions}
              value={selectedUser}
              disabled={usersLoading}
              onChange={(event) => {
                setSelectedUser(event.target.value)
                setShowCertificate(false)
                setFeedback(null)
              }}
            />
            <Select
              label="Departure Reason"
              options={DEPARTURE_REASONS}
              value={reason}
              onChange={(event) => setReason(event.target.value)}
            />
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Input
              label="IdP Deactivation Date"
              type="date"
              value={idpDate}
              onChange={(event) => setIdpDate(event.target.value)}
            />
            <Input
              label="Application Owner (service accounts)"
              placeholder="data-eng@company.com"
              value={applicationOwner}
              onChange={(event) => setApplicationOwner(event.target.value)}
            />
          </div>

          <label className="flex items-center gap-2 text-sm text-slate-700 dark:text-slate-300">
            <input
              type="checkbox"
              checked={isSharedAccount}
              onChange={(event) => setIsSharedAccount(event.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
            />
            Shared service account - block hard deletion
          </label>

          {isSCIMManaged && (
            <SCIMManagedUserWarning
              offboardMode={offboardMode}
              onModeChange={setOffboardMode}
              onOpenPortal={() => window.open('https://portal.azure.com', '_blank')}
            />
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
              disabled={!selectedUser}
              isLoading={openCase.isPending}
              onClick={handleOpenCase}
            >
              {queuedNames.has(selectedUser) ? 'Rescan Case' : 'Open Offboarding Case'}
            </Button>
            <Button
              variant="outline"
              className="flex-1"
              disabled={!selectedUser}
              icon={<FileCheck2 size={16} />}
              onClick={() => setShowCertificate(true)}
            >
              Export Offboarding Certificate
            </Button>
          </div>
        </div>
      </Card>

      {!selectedUser || !offboardingCase ? (
        <SelectionPrompt
          icon={<Users size={40} />}
          title="Open a case to begin offboarding"
          description="InterLock scans owned objects, revokes roles, and stages the hard purge behind a grace period so pipelines are never broken abruptly."
        />
      ) : (
        <div className="space-y-8">
          <OffboardingImpactAssessment
            userName={selectedUser}
            impactItems={[
              {
                label: 'owned object(s) will be reassigned',
                count: offboardingCase.owned_objects.length,
              },
              {
                label: 'role(s) already revoked',
                count: offboardingCase.revoked_roles.length,
              },
              {
                label: 'session(s) aborted',
                count: offboardingCase.aborted_sessions.length,
              },
            ]}
          />

          <OwnedObjectTransfer
            offboardingCase={offboardingCase}
            roles={roles}
            rolesLoading={rolesLoading}
          />

          <OffboardingStagePipeline
            offboardingCase={offboardingCase}
            onExecuteStep={handleExecuteStep}
            onExecutePipeline={handleExecutePipeline}
            isExecuting={executeStep.isPending || executePipeline.isPending}
            activeStepId={activeStepId}
          />

          {showCertificate && certificate && (
            <Card
              title="Offboarding Audit Certificate"
              subtitle={`Generated ${certificate.generated_at.slice(0, 19).replace('T', ' ')}`}
              icon={<FileCheck2 size={20} />}
              extra={
                <Button variant="ghost" size="sm" onClick={downloadCertificate}>
                  Download
                </Button>
              }
            >
              <pre className="max-h-80 overflow-auto rounded-xl bg-slate-50 p-4 font-mono text-[10px] text-slate-600 dark:bg-slate-900 dark:text-slate-300">
                {JSON.stringify(certificate, null, 2)}
              </pre>
            </Card>
          )}
        </div>
      )}
    </div>
  )
}

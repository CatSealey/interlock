import { useState } from 'react'
import { AlertTriangle, Bot, KeyRound, MonitorOff, UserCog } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { ServiceAccountModel } from '@/models/UserGovernance'
import {
  useBlockBrowserLogins,
  useEnforceServiceAccountPolicies,
  useReassignServiceAccountOwner,
  useRegisterServiceAccount,
  useServiceAccountRemediationPlan,
} from '@/hooks/useServiceAccounts'
import type { ServiceAccount } from '@/types/user-governance'
import { DdlPreview } from './shared/DdlPreview'
import { describeApiError } from '@/utils/apiError'

interface ServiceAccountWorkbenchProps {
  account: ServiceAccount
}

const CADENCE_OPTIONS = [
  { label: 'Continuous', value: 'CONTINUOUS' },
  { label: 'Daily', value: 'DAILY' },
  { label: 'Quarterly batch', value: 'QUARTERLY' },
  { label: 'Annual batch', value: 'ANNUAL' },
]

/** Remediation and registration actions for one non-human identity. */
export function ServiceAccountWorkbench({ account }: ServiceAccountWorkbenchProps) {
  const model = new ServiceAccountModel(account)
  const [publicKey, setPublicKey] = useState('')
  const [owner, setOwner] = useState(account.application_owner || '')
  const [businessUnit, setBusinessUnit] = useState(account.business_unit || '')
  const [integrationTool, setIntegrationTool] = useState(account.integration_tool || '')
  const [cadence, setCadence] = useState(account.batch_cadence)
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const buildPlan = useServiceAccountRemediationPlan()
  const enforce = useEnforceServiceAccountPolicies()
  const blockLogins = useBlockBrowserLogins()
  const register = useRegisterServiceAccount()
  const reassignOwner = useReassignServiceAccountOwner()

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
    <div className="space-y-6">
      <Card
        title={`Non-Human Governance Workbench (${account.account_name})`}
        subtitle={`${model.authModeLabel} - ${model.creditLabel} per month`}
        icon={<Bot size={20} />}
        extra={
          <Badge variant={model.riskVariant} size="sm">
            {account.risk}
          </Badge>
        }
      >
        <div className="space-y-6">
          {account.findings.length > 0 && (
            <ul className="space-y-2">
              {account.findings.map((finding) => (
                <li
                  key={finding}
                  className="flex items-start gap-2 rounded-xl border border-amber-100 bg-amber-50/60 p-3 text-xs font-medium text-amber-800 dark:border-amber-900/30 dark:bg-amber-900/10 dark:text-amber-300"
                >
                  <AlertTriangle size={14} className="mt-0.5 shrink-0" />
                  {finding}
                </li>
              ))}
            </ul>
          )}

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Input
              label="Application Owner"
              placeholder="data-eng@company.com"
              value={owner}
              onChange={(event) => setOwner(event.target.value)}
            />
            <Input
              label="Business Unit"
              placeholder="Data Platform"
              value={businessUnit}
              onChange={(event) => setBusinessUnit(event.target.value)}
            />
            <Input
              label="Target Integration"
              placeholder="dbt Cloud"
              value={integrationTool}
              onChange={(event) => setIntegrationTool(event.target.value)}
            />
            <Select
              label="Pipeline Cadence"
              options={CADENCE_OPTIONS}
              value={cadence}
              onChange={(event) => setCadence(event.target.value)}
            />
          </div>

          <Input
            label="RSA Public Key (for key-pair conversion)"
            placeholder="MIIBIjANBgkqhkiG9w0BAQ..."
            value={publicKey}
            onChange={(event) => setPublicKey(event.target.value)}
          />

          {feedback && (
            <p
              className={`text-xs font-bold ${
                feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
              }`}
            >
              {feedback.message}
            </p>
          )}

          <div className="flex flex-wrap gap-3">
            <Button
              variant="outline"
              isLoading={buildPlan.isPending}
              onClick={() =>
                run(
                  () =>
                    buildPlan.mutateAsync({
                      accountName: account.account_name,
                      publicKey: publicKey || undefined,
                    }),
                  'Remediation plan rendered.',
                )
              }
            >
              Preview Remediation
            </Button>
            <Button
              variant="primary"
              icon={<KeyRound size={16} />}
              isLoading={enforce.isPending}
              onClick={() =>
                run(
                  () =>
                    enforce.mutateAsync({
                      accountName: account.account_name,
                      publicKey: publicKey || undefined,
                    }),
                  'Non-human policies enforced.',
                )
              }
            >
              Enforce Non-Human Policies
            </Button>
            <Button
              variant="warning"
              icon={<MonitorOff size={16} />}
              isLoading={blockLogins.isPending}
              onClick={() =>
                run(
                  () => blockLogins.mutateAsync(account.account_name),
                  'Browser logins are now blocked for this account.',
                )
              }
            >
              Block Browser Logins
            </Button>
            <Button
              variant="secondary"
              icon={<UserCog size={16} />}
              isLoading={register.isPending || reassignOwner.isPending}
              onClick={() =>
                run(async () => {
                  if (account.is_registered) {
                    await reassignOwner.mutateAsync({
                      accountName: account.account_name,
                      applicationOwner: owner,
                      businessUnit: businessUnit || undefined,
                    })
                    return
                  }
                  await register.mutateAsync({
                    account_name: account.account_name,
                    application_owner: owner,
                    business_unit: businessUnit,
                    integration_tool: integrationTool,
                    batch_cadence: cadence,
                  })
                }, account.is_registered ? 'Application owner reassigned.' : 'Service account registered.')
              }
            >
              {account.is_registered ? 'Re-assign Application Owner' : 'Register Account'}
            </Button>
          </div>
        </div>
      </Card>

      {buildPlan.data && (
        <DdlPreview
          plan={buildPlan.data}
          title="Remediation DDL"
          fileName={`remediate-${account.account_name}.sql`}
        />
      )}
    </div>
  )
}

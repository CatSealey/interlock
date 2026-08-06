import { useMemo, useState } from 'react'
import { Bot, Coins, Server } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Card } from '@/components/ui/Card'
import { Select } from '@/components/ui/Select'
import { Table } from '@/components/ui/Table'
import { ServiceAccountModel } from '@/models/UserGovernance'
import {
  useServiceAccountCostAttribution,
  useServiceAccountInventory,
  useServiceAccountSummary,
} from '@/hooks/useServiceAccounts'
import type { ServiceAccount } from '@/types/user-governance'
import { ServiceAccountWorkbench } from './ServiceAccountWorkbench'
import { MetricStrip } from './shared/MetricStrip'
import type { Metric } from './shared/MetricStrip'
import { SelectionPrompt } from './shared/SelectionPrompt'

const LOOKBACK_OPTIONS = [
  { label: 'Last 7 days', value: '7' },
  { label: 'Last 30 days', value: '30' },
  { label: 'Last 90 days', value: '90' },
]

export default function ServiceAccounts() {
  const [lookbackDays, setLookbackDays] = useState('30')
  const [selectedAccountName, setSelectedAccountName] = useState<string | null>(null)

  const lookback = Number(lookbackDays)
  const { data: accounts, isLoading } = useServiceAccountInventory(lookback)
  const { data: summary, isLoading: summaryLoading } = useServiceAccountSummary(lookback)
  const { data: costs } = useServiceAccountCostAttribution(lookback)

  const selectedAccount = useMemo(
    () => accounts?.find((account) => account.account_name === selectedAccountName),
    [accounts, selectedAccountName],
  )

  const topSpenders = useMemo(
    () =>
      Object.entries(costs || {})
        .sort(([, a], [, b]) => b - a)
        .slice(0, 5),
    [costs],
  )

  const metrics: Metric[] = [
    { label: 'Service Principals', value: summary?.service_principals ?? 0 },
    { label: 'Key-Pair Auth', value: summary?.key_pair_authenticated ?? 0 },
    {
      label: 'Interactive Logins',
      value: summary?.interactive_logins_detected ?? 0,
      variant: (summary?.interactive_logins_detected ?? 0) > 0 ? 'danger' : undefined,
      hint: 'ABUSE',
    },
    {
      label: 'No Owner',
      value: summary?.unregistered_owners ?? 0,
      variant: (summary?.unregistered_owners ?? 0) > 0 ? 'warning' : undefined,
      hint: 'ACTION',
    },
    {
      label: 'Over-Privileged',
      value: summary?.over_privileged ?? 0,
      variant: (summary?.over_privileged ?? 0) > 0 ? 'danger' : undefined,
      hint: 'ADMIN',
    },
    { label: 'Credits', value: summary?.total_monthly_credits ?? 0 },
  ]

  return (
    <div className="space-y-8">
      <Card
        title="Service Account & Non-Human Identity Registry"
        subtitle="Classification, login guard and compute attribution"
        icon={<Bot size={20} />}
        extra={
          <div className="w-44">
            <Select
              options={LOOKBACK_OPTIONS}
              value={lookbackDays}
              onChange={(event) => setLookbackDays(event.target.value)}
            />
          </div>
        }
      >
        <MetricStrip metrics={metrics} isLoading={summaryLoading} />
      </Card>

      <div className="grid grid-cols-1 gap-8 xl:grid-cols-3">
        <div className="xl:col-span-2">
          <Card
            title="Service Account Inventory"
            subtitle="Riskiest accounts first"
            icon={<Server size={20} />}
            noPadding
          >
            <Table<ServiceAccount>
              data={accounts || []}
              keyExtractor={(account) => account.account_name}
              emptyMessage={
                isLoading ? 'Loading inventory...' : 'No non-human identities found.'
              }
              columns={[
                {
                  header: 'Account',
                  accessorKey: 'account_name',
                  render: (_value, account) => (
                    <button
                      type="button"
                      className="text-left font-bold dark:text-white"
                      onClick={() => setSelectedAccountName(account.account_name)}
                    >
                      {account.account_name}
                    </button>
                  ),
                },
                {
                  header: 'Integration',
                  accessorKey: 'integration_tool',
                  render: (value) => (
                    <span className="text-xs text-slate-500">
                      {value ? String(value) : 'unregistered'}
                    </span>
                  ),
                },
                {
                  header: 'Application Owner',
                  accessorKey: 'application_owner',
                  render: (_value, account) => {
                    const model = new ServiceAccountModel(account)
                    return (
                      <span
                        className={`font-mono text-[10px] ${
                          account.application_owner
                            ? 'text-slate-500'
                            : 'font-bold text-rose-600'
                        }`}
                      >
                        {model.ownerLabel}
                      </span>
                    )
                  },
                },
                {
                  header: 'Auth Mode',
                  accessorKey: 'auth_mode',
                  render: (_value, account) => {
                    const model = new ServiceAccountModel(account)
                    return (
                      <Badge variant={model.usesPassword ? 'danger' : 'slate'} size="sm">
                        {model.authModeLabel}
                      </Badge>
                    )
                  },
                },
                {
                  header: 'Monthly Burn',
                  accessorKey: 'monthly_credit_burn',
                  render: (value) => (
                    <span className="text-xs font-bold dark:text-white">
                      {Number(value).toLocaleString()} credits
                    </span>
                  ),
                },
                {
                  header: 'Risk',
                  accessorKey: 'risk',
                  render: (_value, account) => {
                    const model = new ServiceAccountModel(account)
                    return (
                      <Badge variant={model.riskVariant} size="sm">
                        {account.risk}
                      </Badge>
                    )
                  },
                },
              ]}
            />
          </Card>
        </div>

        <Card
          title="Compute Attribution"
          subtitle={`Top spenders over ${lookbackDays} days`}
          icon={<Coins size={20} />}
          iconColor="text-amber-600"
        >
          {topSpenders.length === 0 ? (
            <p className="py-6 text-center text-sm text-slate-500">
              No attributed compute in this window.
            </p>
          ) : (
            <div className="space-y-3">
              {topSpenders.map(([name, credits]) => (
                <div
                  key={name}
                  className="rounded-xl border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-900"
                >
                  <div className="mb-1 flex items-center justify-between">
                    <span className="font-mono text-xs dark:text-white">{name}</span>
                    <span className="text-xs font-bold text-slate-500">
                      {credits.toLocaleString()} cr
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
                    <div
                      className="h-full bg-amber-500"
                      style={{
                        width: `${Math.min(100, (credits / (topSpenders[0][1] || 1)) * 100)}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      {selectedAccount ? (
        <ServiceAccountWorkbench account={selectedAccount} />
      ) : (
        <SelectionPrompt
          icon={<Bot size={40} />}
          title="Select a service account to govern"
          description="Classify identities as TYPE = SERVICE, convert password auth to key-pairs, block browser logins, and map every automated account to an application owner."
        />
      )}
    </div>
  )
}

import { useEffect, useState } from 'react'
import { RefreshCw, Zap, LogOut, Plus, Loader, Copy, CheckCircle, AlertCircle, KeyRound } from 'lucide-react'
import type { Database } from '@/types/database'
import type { DatabaseStatus } from '@/models/DatabaseStatus'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { Modal } from '@/components/ui/Modal'
import { Select } from '@/components/ui/Select'
import {
  useDeploymentPlan,
  useDeployDatabaseRoles,
  useGetDatabaseRoleStatusBulk,
  useDatabaseRoleNames,
  useGrantDatabaseRoleToAccountRole,
} from '@/hooks/useDatabase'
import { useRoles } from '@/hooks/useRBAC'
import { DatabaseStatusCell } from './DatabaseStatusCell'

interface DiscoveryTabProps {
  databases: Database[] | undefined
  onStandardize: (dbName: string) => void
  onOffboard: (dbName: string) => void
  onManage: (dbName: string) => void
  standardizingDb: string | null
  offboardingDb: string | null
  managingDb: string | null
}

export default function DiscoveryTab({
  databases,
  onStandardize,
  onOffboard,
  onManage,
  standardizingDb,
  offboardingDb,
  managingDb,
}: DiscoveryTabProps) {
  const databaseNames = (databases || []).map((db) => db.database_name)
  const { data: statusByDatabase, isLoading: statusLoading } = useGetDatabaseRoleStatusBulk(databaseNames)

  return (
    <div className="space-y-6">
      <StandardCard
        noPadding
        title="Database Governance Discovery"
        subtitle="Real-time analysis of standardized role deployments"
        icon={<RefreshCw size={20} />}
      >
        <Table<Database>
          data={databases || []}
          keyExtractor={(db) => db.database_name}
          emptyMessage="No Snowflake databases found. Check the active role has visibility on SHOW DATABASES."
          columns={[
            {
              header: 'Status',
              accessorKey: 'database_name',
              className: 'w-16',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="overall" />
            },
            {
              header: 'Database',
              accessorKey: 'database_name',
              className: 'font-bold'
            },
            {
              header: 'Governance',
              accessorKey: 'is_managed',
              render: (_, db) => <span className={db.is_managed ? 'text-emerald-700 dark:text-emerald-300' : 'text-amber-700 dark:text-amber-300'}>{db.is_managed ? 'Managed' : 'Unmanaged'}</span>
            },
            {
              header: 'DB Roles',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="db_roles" />
            },
            {
              header: 'DB Grants',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="db_grants" />
            },
            {
              header: 'DB Perms',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="db_permissions" />
            },
            {
              header: 'Sch Roles',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="schema_roles" />
            },
            {
              header: 'Sch Grants',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="schema_grants" />
            },
            {
              header: 'Sch Perms',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="schema_permissions" />
            },
            {
              header: 'Non-Std',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell statusData={statusByDatabase?.[db.database_name]} isLoading={statusLoading} type="non_standard" />
            },
            {
              header: 'Actions',
              accessorKey: 'database_name',
              render: (_, db) => (
                <DatabaseActions
                  db={db}
                  status={statusByDatabase?.[db.database_name]}
                  onStandardize={onStandardize}
                  onOffboard={onOffboard}
                  onManage={onManage}
                  standardizingDb={standardizingDb}
                  offboardingDb={offboardingDb}
                  managingDb={managingDb}
                />
              )
            }
          ]}
        />
      </StandardCard>
    </div>
  )
}

interface DatabaseActionsProps {
  db: Database
  status: DatabaseStatus | undefined
  onStandardize: (dbName: string) => void
  onOffboard: (dbName: string) => void
  onManage: (dbName: string) => void
  standardizingDb: string | null
  offboardingDb: string | null
  managingDb: string | null
}

function DatabaseActions({
  db,
  status,
  onStandardize,
  onOffboard,
  onManage,
  standardizingDb,
  offboardingDb,
  managingDb
}: DatabaseActionsProps) {
  const [deploymentOpen, setDeploymentOpen] = useState(false)
  const [grantOpen, setGrantOpen] = useState(false)
  // Status hasn't loaded yet: assume there may be something to do rather than
  // hiding the actions, so the buttons don't flash in once the status query resolves.
  const needsDeployment = status ? status.needsDeployment : true
  const needsStandardization = status ? status.needsStandardization : true

  return (
    <>
      <div className="flex gap-2">
        {!db.is_managed && <Button variant="ghost" size="icon" onClick={() => onManage(db.database_name)} isLoading={managingDb === db.database_name} title="Onboard database" className="text-emerald-600 hover:text-emerald-700"><Plus size={14} /></Button>}
        {db.is_managed && needsDeployment && (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setDeploymentOpen(true)}
            title="Deploy standardized roles"
            className="text-primary-600 hover:text-primary-700 hover:bg-primary-50 dark:hover:bg-primary-900/20"
          >
            <Zap size={14} />
          </Button>
        )}
        {db.is_managed && needsStandardization && (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => onStandardize(db.database_name)}
            isLoading={standardizingDb === db.database_name}
            title="Fix non-standard roles"
            className="text-amber-600 hover:text-amber-700 hover:bg-amber-50 dark:hover:bg-amber-900/20"
          >
            <RefreshCw size={14} />
          </Button>
        )}
        {db.is_managed && (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setGrantOpen(true)}
            title="Grant a database role to an account role"
            className="text-indigo-600 hover:text-indigo-700 hover:bg-indigo-50 dark:hover:bg-indigo-900/20"
          >
            <KeyRound size={14} />
          </Button>
        )}
        <Button
          variant="ghost"
          size="icon"
          onClick={() => onOffboard(db.database_name)}
          isLoading={offboardingDb === db.database_name}
          title="Offboard database"
          className="text-rose-600 hover:text-rose-700 hover:bg-rose-50 dark:hover:bg-rose-900/20"
        >
          <LogOut size={14} />
        </Button>
      </div>
      <DeploymentModal
        databaseName={deploymentOpen ? db.database_name : ''}
        onClose={() => setDeploymentOpen(false)}
      />
      <GrantRoleModal
        databaseName={grantOpen ? db.database_name : ''}
        onClose={() => setGrantOpen(false)}
      />
    </>
  )
}

interface DeploymentModalProps {
  databaseName: string
  onClose: () => void
}

function DeploymentModal({ databaseName, onClose }: DeploymentModalProps) {
  const { data: plan, isLoading: planLoading, isFetching: planFetching } = useDeploymentPlan(databaseName)
  const deployMutation = useDeployDatabaseRoles(databaseName)
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null)
  const { reset: resetDeployment } = deployMutation

  useEffect(() => {
    if (!databaseName) {
      resetDeployment()
      setCopiedIndex(null)
    }
  }, [databaseName, resetDeployment])

  const copyStatement = async (statement: string, index: number) => {
    await navigator.clipboard.writeText(statement)
    setCopiedIndex(index)
    window.setTimeout(() => setCopiedIndex(null), 2000)
  }

  return (
    <Modal
      isOpen={Boolean(databaseName)}
      onClose={onClose}
      title={`Deploy roles to ${databaseName}`}
      icon={<Zap size={20} className="text-primary-600" />}
      maxWidth="2xl"
      footer={(
        <>
          <Button variant="ghost" onClick={onClose}>Close</Button>
          <Button
            variant="success"
            onClick={() => deployMutation.mutate()}
            isLoading={deployMutation.isPending}
            // Re-enabled once the refreshed plan comes back non-empty: a run
            // that only partly converges should be repeatable without
            // reopening the modal.
            disabled={!plan || plan.total_statements === 0 || planFetching}
            icon={<Zap size={16} />}
          >
            Execute commands
          </Button>
        </>
      )}
    >
      {planLoading ? (
        <div className="flex h-40 flex-col items-center justify-center gap-3 text-slate-500">
          <Loader className="animate-spin text-primary-600" size={24} />
          <p className="text-sm">Generating deployment commands...</p>
        </div>
      ) : !plan ? (
        <p className="py-10 text-center text-sm text-slate-500">No deployment plan is available.</p>
      ) : (
        <div className="space-y-4">
          <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 dark:border-slate-700 dark:bg-slate-900">
            <p className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
              {plan.total_statements === 0
                ? `${databaseName} already matches the standardised model`
                : `${plan.total_statements} command${plan.total_statements === 1 ? '' : 's'} will be executed`}
              {planFetching && <Loader className="animate-spin text-primary-600" size={14} />}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {plan.total_statements === 0
                ? 'Nothing outstanding — no roles, hierarchy grants or privileges are missing.'
                : 'Review the generated Snowflake statements before execution.'}
            </p>
          </div>

          <div className="max-h-80 space-y-2 overflow-y-auto rounded-lg border border-slate-200 p-3 dark:border-slate-700">
            {plan.statements.map((statement, index) => (
              <div key={`${index}-${statement}`} className="rounded-md bg-slate-900 p-3 text-white">
                <div className="mb-2 flex items-center justify-between text-[10px] uppercase tracking-wider text-slate-400">
                  <span>Command {index + 1}</span>
                  <button
                    type="button"
                    onClick={() => copyStatement(statement, index)}
                    title="Copy command"
                    className="text-slate-400 hover:text-white"
                  >
                    {copiedIndex === index ? <CheckCircle size={14} /> : <Copy size={14} />}
                  </button>
                </div>
                <code className="block whitespace-pre-wrap break-words text-xs leading-relaxed text-slate-200">
                  {statement}
                </code>
              </div>
            ))}
          </div>

          {deployMutation.isSuccess && (
            <div className="flex items-start gap-3 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-emerald-700 dark:border-emerald-800 dark:bg-emerald-900/20 dark:text-emerald-300">
              <CheckCircle size={18} className="mt-0.5 shrink-0" />
              <div>
                <p className="text-sm font-semibold">
                  {deployMutation.data?.statements_executed ?? 0} command
                  {deployMutation.data?.statements_executed === 1 ? '' : 's'} executed
                </p>
                <p className="mt-1 text-xs">
                  {plan.total_statements === 0
                    ? `${databaseName} now matches the standardised model.`
                    : `${plan.total_statements} command${plan.total_statements === 1 ? '' : 's'} still outstanding for ${databaseName} — Snowflake reports these as not yet applied.`}
                </p>
              </div>
            </div>
          )}

          {deployMutation.isError && (
            <div className="flex items-start gap-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-rose-700 dark:border-rose-800 dark:bg-rose-900/20 dark:text-rose-300">
              <AlertCircle size={18} className="mt-0.5 shrink-0" />
              <div>
                <p className="text-sm font-semibold">Command execution failed</p>
                <p className="mt-1 text-xs">
                  {deployMutation.error instanceof Error
                    ? deployMutation.error.message
                    : 'Snowflake rejected the deployment. Check the backend logs and permissions.'}
                </p>
              </div>
            </div>
          )}
        </div>
      )}
    </Modal>
  )
}

interface GrantRoleModalProps {
  databaseName: string
  onClose: () => void
}

function GrantRoleModal({ databaseName, onClose }: GrantRoleModalProps) {
  const { data: databaseRoles = [], isLoading: rolesLoading } = useDatabaseRoleNames(databaseName)
  const { data: accountRoles = [] } = useRoles()
  const [roleName, setRoleName] = useState('')
  const [accountRoleName, setAccountRoleName] = useState('')
  const grantMutation = useGrantDatabaseRoleToAccountRole()

  useEffect(() => {
    if (!databaseName) {
      setRoleName('')
      setAccountRoleName('')
      grantMutation.reset()
    }
    // Keyed on databaseName only: grantMutation's identity changes as its state changes, so
    // listing it would re-run this reset on every mutation update.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [databaseName])

  const sqlPreview = roleName && accountRoleName
    ? `GRANT DATABASE ROLE ${databaseName}.${roleName} TO ROLE ${accountRoleName};`
    : ''

  return (
    <Modal
      isOpen={Boolean(databaseName)}
      onClose={onClose}
      title={`Grant a database role in ${databaseName}`}
      icon={<KeyRound size={20} className="text-indigo-600" />}
      footer={(
        <>
          <Button variant="ghost" onClick={onClose}>Close</Button>
          <Button
            variant="success"
            onClick={() => grantMutation.mutate({ databaseName, roleName, accountRoleName })}
            isLoading={grantMutation.isPending}
            disabled={!roleName || !accountRoleName}
            icon={<KeyRound size={16} />}
          >
            Grant
          </Button>
        </>
      )}
    >
      <div className="space-y-4">
        <p className="text-sm text-slate-500">
          A database role can't be granted directly to a user in Snowflake — it must first be
          granted to an account role, which is then granted to whoever needs the access.
        </p>

        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Database role</label>
          {rolesLoading ? (
            <div className="flex items-center gap-2 text-sm text-slate-500"><Loader className="animate-spin" size={14} /> Loading deployed roles...</div>
          ) : (
            <Select
              value={roleName}
              onChange={(event) => setRoleName(event.target.value)}
              options={[{ label: 'Select database role', value: '' }, ...databaseRoles.map((role) => ({ label: role, value: role }))]}
            />
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Account role to grant it to</label>
          <Select
            value={accountRoleName}
            onChange={(event) => setAccountRoleName(event.target.value)}
            options={[{ label: 'Select account role', value: '' }, ...accountRoles.map((role) => ({ label: role.name, value: role.name }))]}
          />
        </div>

        {sqlPreview && (
          <div className="bg-gray-950 p-3 rounded-lg text-xs font-mono text-gray-300 overflow-auto border border-gray-800">
            {sqlPreview}
          </div>
        )}

        {grantMutation.isSuccess && (
          <div className="flex items-start gap-3 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-emerald-700 dark:border-emerald-800 dark:bg-emerald-900/20 dark:text-emerald-300">
            <CheckCircle size={18} className="mt-0.5 shrink-0" />
            <p className="text-sm">{grantMutation.data?.message}</p>
          </div>
        )}

        {(grantMutation.isError || (grantMutation.isSuccess && grantMutation.data && !grantMutation.data.success)) && (
          <div className="flex items-start gap-3 rounded-lg border border-rose-200 bg-rose-50 p-3 text-rose-700 dark:border-rose-800 dark:bg-rose-900/20 dark:text-rose-300">
            <AlertCircle size={18} className="mt-0.5 shrink-0" />
            <p className="text-sm">
              {grantMutation.data?.errors?.join('; ')
                || (grantMutation.error instanceof Error ? grantMutation.error.message : 'Snowflake rejected the grant.')}
            </p>
          </div>
        )}
      </div>
    </Modal>
  )
}


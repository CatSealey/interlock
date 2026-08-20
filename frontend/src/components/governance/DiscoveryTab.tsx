import { RefreshCw, Zap, LogOut, Plus } from 'lucide-react'
import type { Database } from '@/types/database'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { DatabaseStatusCell } from './DatabaseStatusCell'

interface DiscoveryTabProps {
  databases: Database[] | undefined
  onDeploy: (dbName: string) => void
  onStandardize: (dbName: string) => void
  onOffboard: (dbName: string) => void
  onManage: (dbName: string) => void
  deployingDb: string | null
  standardizingDb: string | null
  offboardingDb: string | null
  managingDb: string | null
}

export default function DiscoveryTab({
  databases,
  onDeploy,
  onStandardize,
  onOffboard,
  onManage,
  deployingDb,
  standardizingDb,
  offboardingDb,
  managingDb,
}: DiscoveryTabProps) {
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
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="overall" />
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
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="db_roles" />
            },
            {
              header: 'DB Grants',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="db_grants" />
            },
            {
              header: 'DB Perms',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="db_permissions" />
            },
            {
              header: 'Sch Roles',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="schema_roles" />
            },
            {
              header: 'Sch Grants',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="schema_grants" />
            },
            {
              header: 'Sch Perms',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="schema_permissions" />
            },
            {
              header: 'Non-Std',
              accessorKey: 'database_name',
              className: 'text-center',
              render: (_, db) => <DatabaseStatusCell name={db.database_name} type="non_standard" />
            },
            {
              header: 'Actions',
              accessorKey: 'database_name',
              render: (_, db) => (
                <DatabaseActions
                  db={db}
                  onDeploy={onDeploy}
                  onStandardize={onStandardize}
                  onOffboard={onOffboard}
                  onManage={onManage}
                  deployingDb={deployingDb}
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
  onDeploy: (dbName: string) => void
  onStandardize: (dbName: string) => void
  onOffboard: (dbName: string) => void
  onManage: (dbName: string) => void
  deployingDb: string | null
  standardizingDb: string | null
  offboardingDb: string | null
  managingDb: string | null
}

function DatabaseActions({
  db,
  onDeploy,
  onStandardize,
  onOffboard,
  onManage,
  deployingDb,
  standardizingDb,
  offboardingDb,
  managingDb
}: DatabaseActionsProps) {
  return (
    <div className="flex gap-2">
      {!db.is_managed && <Button variant="ghost" size="icon" onClick={() => onManage(db.database_name)} isLoading={managingDb === db.database_name} title="Onboard database" className="text-emerald-600 hover:text-emerald-700"><Plus size={14} /></Button>}
      <Button
        variant="ghost"
        size="icon"
        onClick={() => onDeploy(db.database_name)}
        isLoading={deployingDb === db.database_name}
        title="Deploy standardized roles"
        className="text-primary-600 hover:text-primary-700 hover:bg-primary-50 dark:hover:bg-primary-900/20"
      >
        <Zap size={14} />
      </Button>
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
  )
}


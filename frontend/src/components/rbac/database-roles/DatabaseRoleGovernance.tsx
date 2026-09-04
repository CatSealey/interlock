import { useState } from 'react'
import {
  useManagedDatabases,
  useUnmanagedDatabases,
  useManageDatabase,
  useStandardizeDatabaseRoles,
  useOffboardDatabaseRoles,
} from '@/hooks/useDatabase'
import { Loader, Search, Database as DatabaseIcon, Scroll, ShieldCheck, KeyRound } from 'lucide-react'
import { Tabs } from '@/components/ui/Tabs'
import { RbacTabHeader } from '../shared/RbacTabHeader'
import DiscoveryTab from './DiscoveryTab'
import RoleCatalogTab from './RoleCatalogTab'
import AccountRoleMappingTab from './AccountRoleMappingTab'
import AuditTrailTab from './AuditTrailTab'

export default function DatabaseRoleGovernance() {
  const [activeTab, setActiveTab] = useState<'catalog' | 'discovery' | 'mapping' | 'audit'>('catalog')
  const [standardizingDb, setStandardizingDb] = useState<string | null>(null)
  const [offboardingDb, setOffboardingDb] = useState<string | null>(null)

  const { data: databases, isLoading: databasesLoading } = useManagedDatabases()
  const { data: unmanagedDatabases = [], isLoading: unmanagedLoading } = useUnmanagedDatabases()
  const manageDatabase = useManageDatabase()
  const managedNames = new Set((databases || []).map((db) => db.database_name))
  const discoveredDatabases = [
    ...(databases || []),
    // The managed and unmanaged lists are invalidated by separate queries, so
    // they can briefly disagree right after an onboard/offboard mutation.
    // Prefer the managed copy of a database rather than rendering both.
    ...unmanagedDatabases
      .filter((database_name) => !managedNames.has(database_name))
      .map((database_name) => ({ database_name, is_managed: false })),
  ]

  const standardizeAllRoles = useStandardizeDatabaseRoles()
  const offboardAllRoles = useOffboardDatabaseRoles()

  const handleStandardize = (dbName: string) => {
    setStandardizingDb(dbName)
    standardizeAllRoles.mutate(dbName, { onSettled: () => setStandardizingDb(null) })
  }

  const handleOffboard = (dbName: string) => {
    setOffboardingDb(dbName)
    offboardAllRoles.mutate(dbName, { onSettled: () => setOffboardingDb(null) })
  }

  if (databasesLoading || unmanagedLoading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader className="animate-spin text-primary-600" size={32} />
        <p className="text-slate-500">Loading database governance...</p>
      </div>
    )
  }

  const tabItems = [
    { id: 'catalog', label: 'Role Catalog', icon: DatabaseIcon },
    { id: 'discovery', label: 'Discovery', icon: Search },
    { id: 'mapping', label: 'Account Role Mapping', icon: KeyRound },
    { id: 'audit', label: 'Audit Trail', icon: Scroll },
  ]

  return (
    <div className="space-y-6">
      <RbacTabHeader
        title="Database Role Governance"
        description="Discover, standardize, and deploy managed database roles across your account."
        icon={<ShieldCheck size={24} />}
      />

      {/* Tabs */}
      <Tabs
        activeId={activeTab}
        onChange={(id: string) => setActiveTab(id as any)}
        items={tabItems}
      />

      {/* Role Catalog Tab */}
      {activeTab === 'catalog' && <RoleCatalogTab />}

      {/* Discovery Tab */}
      {activeTab === 'discovery' && (
        <DiscoveryTab
          databases={discoveredDatabases}
          onManage={(dbName) => manageDatabase.mutate({ databaseName: dbName, isManaged: true })}
          onStandardize={handleStandardize}
          onOffboard={handleOffboard}
          standardizingDb={standardizingDb}
          offboardingDb={offboardingDb}
          managingDb={manageDatabase.isPending ? manageDatabase.variables?.databaseName || null : null}
        />
      )}

      {/* Account Role Mapping Tab */}
      {activeTab === 'mapping' && <AccountRoleMappingTab />}

      {/* Audit Trail Tab */}
      {activeTab === 'audit' && <AuditTrailTab />}
    </div>
  )
}


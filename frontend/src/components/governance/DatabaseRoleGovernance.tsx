import { useState } from 'react'
import {
  useManagedDatabases,
  useUnmanagedDatabases,
  useManageDatabase,
  useDeployDatabaseRoles,
  useStandardizeDatabaseRoles,
  useOffboardDatabaseRoles,
} from '@/hooks/useDatabase'
import { Loader, Search, Database as DatabaseIcon, Rocket, Scroll, ShieldCheck } from 'lucide-react'
import { Tabs } from '@/components/ui/Tabs'
import { RbacTabHeader } from '@/components/rbac/RbacTabHeader'
import DiscoveryTab from './DiscoveryTab'
import RoleCatalogTab from './RoleCatalogTab'
import DeploymentTab from './DeploymentTab'
import AuditTrailTab from './AuditTrailTab'

export default function DatabaseRoleGovernance() {
  const [activeTab, setActiveTab] = useState<'catalog' | 'discovery' | 'deployment' | 'audit'>('catalog')
  const [deployingDb, setDeployingDb] = useState<string | null>(null)
  const [standardizingDb, setStandardizingDb] = useState<string | null>(null)
  const [offboardingDb, setOffboardingDb] = useState<string | null>(null)

  const { data: databases, isLoading: databasesLoading } = useManagedDatabases()
  const { data: unmanagedDatabases = [], isLoading: unmanagedLoading } = useUnmanagedDatabases()
  const manageDatabase = useManageDatabase()
  const discoveredDatabases = [
    ...(databases || []),
    ...unmanagedDatabases.map((database_name) => ({ database_name, is_managed: false })),
  ]

  // Create mutation hooks for action buttons
  const deployAllRoles = useDeployDatabaseRoles(deployingDb || '')
  const standardizeAllRoles = useStandardizeDatabaseRoles(standardizingDb || '')
  const offboardAllRoles = useOffboardDatabaseRoles(offboardingDb || '')

  const handleDeploy = (dbName: string) => {
    setDeployingDb(dbName)
    deployAllRoles.mutate()
  }

  const handleStandardize = (dbName: string) => {
    setStandardizingDb(dbName)
    standardizeAllRoles.mutate()
  }

  const handleOffboard = (dbName: string) => {
    setOffboardingDb(dbName)
    offboardAllRoles.mutate()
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
    { id: 'deployment', label: 'Deployment', icon: Rocket },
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
          onDeploy={handleDeploy}
          onStandardize={handleStandardize}
          onOffboard={handleOffboard}
          deployingDb={deployingDb}
          standardizingDb={standardizingDb}
          offboardingDb={offboardingDb}
          managingDb={manageDatabase.isPending ? manageDatabase.variables?.databaseName || null : null}
        />
      )}

      {/* Deployment Tab */}
      {activeTab === 'deployment' && <DeploymentTab />}

      {/* Audit Trail Tab */}
      {activeTab === 'audit' && <AuditTrailTab />}
    </div>
  )
}


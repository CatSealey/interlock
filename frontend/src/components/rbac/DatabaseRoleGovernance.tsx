import { useState } from 'react'
import {
  useManagedDatabases,
  useDeployDatabaseRoles,
  useStandardizeDatabaseRoles,
  useOffboardDatabaseRoles,
} from '@/hooks/useDatabase'
import { Loader, Search, Database as DatabaseIcon, Rocket, Scroll, ShieldCheck } from 'lucide-react'
import { Tabs } from '@/components/ui/Tabs'
import { PageHeader } from '../ui/PageHeader'
import DiscoveryTab from '../governance/DiscoveryTab'
import RoleCatalogTab from '../governance/RoleCatalogTab'
import DeploymentTab from '../governance/DeploymentTab'
import AuditTrailTab from '../governance/AuditTrailTab'

export default function DatabaseRoleGovernance() {
  const [activeTab, setActiveTab] = useState<'discovery' | 'catalog' | 'deployment' | 'audit'>('discovery')
  const [deployingDb, setDeployingDb] = useState<string | null>(null)
  const [standardizingDb, setStandardizingDb] = useState<string | null>(null)
  const [offboardingDb, setOffboardingDb] = useState<string | null>(null)

  const { data: databases, isLoading: databasesLoading } = useManagedDatabases()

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

  if (databasesLoading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader className="animate-spin text-primary-600" size={32} />
        <p className="text-slate-500">Loading database governance...</p>
      </div>
    )
  }

  const tabItems = [
    { id: 'discovery', label: 'Discovery', icon: Search },
    { id: 'catalog', label: 'Role Catalog', icon: DatabaseIcon },
    { id: 'deployment', label: 'Deployment', icon: Rocket },
    { id: 'audit', label: 'Audit Trail', icon: Scroll },
  ]

  return (
    <div className="space-y-6">
      <PageHeader
        title="Database Role Governance"
        description="Discover, standardize, and deploy managed database roles across your account."
        icon={<ShieldCheck size={24} />}
      />

      {/* Tabs */}
      <Tabs
        activeId={activeTab}
        onChange={(id: any) => setActiveTab(id)}
        items={tabItems}
      />

      {/* Discovery Tab */}
      {activeTab === 'discovery' && (
        <DiscoveryTab
          databases={databases}
          onDeploy={handleDeploy}
          onStandardize={handleStandardize}
          onOffboard={handleOffboard}
          deployingDb={deployingDb}
          standardizingDb={standardizingDb}
          offboardingDb={offboardingDb}
        />
      )}

      {/* Role Catalog Tab */}
      {activeTab === 'catalog' && <RoleCatalogTab />}

      {/* Deployment Tab */}
      {activeTab === 'deployment' && <DeploymentTab />}

      {/* Audit Trail Tab */}
      {activeTab === 'audit' && <AuditTrailTab />}
    </div>
  )
}


import { useState, useEffect } from 'react'
import {
  Key,
  Database,
  Table,
  ShieldCheck,
  Loader,
} from 'lucide-react'
import {
  useCreateDatabase,
  useCreateControlTables,
  useVerifyPermissions,
} from '@/hooks/useSetup'
import { SetupWizardHeader } from './SetupWizardHeader'
import { SetupStageItem } from './SetupStageItem'
import { SetupStatusResponse } from '@/types/setup'
import { useProviderName } from '@/hooks/useProvider'

interface SetupWizardModalProps {
  setupStatus?: SetupStatusResponse
  isLoading: boolean
}

export default function SetupWizardModal({ setupStatus, isLoading }: SetupWizardModalProps) {
  const providerName = useProviderName()
  const [isCollapsed, setIsCollapsed] = useState(true)
  const [hasInitializedState, setHasInitializedState] = useState(false)

  const createDatabase = useCreateDatabase()
  const createControlTables = useCreateControlTables()
  const verifyPermissions = useVerifyPermissions()

  // Initialize collapse state based on completion status
  useEffect(() => {
    if (setupStatus) {
      if (!setupStatus.overall_complete) {
        setIsCollapsed(false)
      } else if (!hasInitializedState) {
        setIsCollapsed(true)
      }
      setHasInitializedState(true)
    }
  }, [setupStatus?.overall_complete, hasInitializedState])

  const stages = setupStatus
    ? [
      {
        num: 1,
        name: 'Credentials',
        description: `Verify ${providerName} connection`,
        status: setupStatus.stage_1,
        action: null,
        icon: <Key size={24} />,
      },
      {
        num: 2,
        name: 'Database',
        description: 'Create INTERLOCK_DB and INTERLOCK_CONTROLS schema',
        status: setupStatus.stage_2,
        action: () => createDatabase.mutate(),
        isLoading: createDatabase.isPending,
        icon: <Database size={24} />,
      },
      {
        num: 3,
        name: 'Control Tables',
        description: 'Create all required governance tables',
        status: setupStatus.stage_3,
        action: () => createControlTables.mutate(),
        isLoading: createControlTables.isPending,
        icon: <Table size={24} />,
      },
      {
        num: 4,
        name: 'Permissions',
        description: 'Grant necessary permissions',
        status: setupStatus.stage_4,
        action: () => verifyPermissions.mutate(),
        isLoading: verifyPermissions.isPending,
        icon: <ShieldCheck size={24} />,
      },
    ]
    : []

  return (
    <div className={`w-full transition-all duration-300 ${isCollapsed ? '' : 'p-8'}`}>
      {isLoading || !setupStatus ? (
        <div className="flex items-center justify-center p-8 min-h-[100px]">
          <div className="flex items-center gap-3">
            <Loader className="animate-spin text-primary-600" size={20} />
            <p className="text-sm font-medium text-slate-500">Retrieving environment state...</p>
          </div>
        </div>
      ) : (
        <>
          <SetupWizardHeader
            status={setupStatus}
            isCollapsed={isCollapsed}
            onToggle={() => setIsCollapsed(!isCollapsed)}
          />

          {!isCollapsed && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {stages.map((stage) => (
                <SetupStageItem key={stage.num} {...stage} />
              ))}
            </div>
          )}

          {/* Success State - Only show when expanded and complete */}
          {!isCollapsed && setupStatus.overall_complete && (
            <div className="p-6 bg-emerald-50 dark:bg-emerald-900/10 border border-emerald-100 dark:border-emerald-800 rounded-2xl mt-6">
              <div className="flex items-start gap-4">
                <div className="p-2 bg-emerald-100 dark:bg-emerald-800 rounded-xl text-emerald-600 dark:text-emerald-400">
                  <ShieldCheck size={24} />
                </div>
                <div>
                  <h4 className="font-bold text-emerald-900 dark:text-emerald-100 mb-1">Setup Complete!</h4>
                  <p className="text-sm text-emerald-700 dark:text-emerald-300">
                    {`Your ${providerName} governance infrastructure is fully configured and ready.`}
                  </p>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

import { useState, useEffect } from 'react'
import {
  CheckCircle,
  Loader,
  Key,
  Database,
  Table,
  ShieldCheck,
  Wand2,
  ChevronDown,
  ChevronUp,
  AlertTriangle,
  Settings
} from 'lucide-react'
import { useSetupStatus, useCreateDatabase, useCreateControlTables, useVerifyPermissions } from '@/hooks/useSetup'
import EnvironmentBadge from './EnvironmentBadge'

export default function SetupWizardModal() {
  const { data: setupStatus, isLoading } = useSetupStatus()
  const [isCollapsed, setIsCollapsed] = useState(true)
  const [hasInitializedState, setHasInitializedState] = useState(false)

  const createDatabase = useCreateDatabase()
  const createControlTables = useCreateControlTables()
  const verifyPermissions = useVerifyPermissions()

  // Initialize collapse state based on completion status
  useEffect(() => {
    if (setupStatus) {
      // If we just loaded and it's not complete, expand it
      // If setup BECOMES incomplete (e.g. new requirements added), expand it if it was previously considered initialized
      if (!setupStatus.overall_complete) {
        setIsCollapsed(false)
      } else if (!hasInitializedState) {
        // Only auto-collapse on initial load if complete
        setIsCollapsed(true)
      }
      setHasInitializedState(true)
    }
  }, [setupStatus?.overall_complete])

  if (isLoading || !setupStatus) {
    return (
      <div className="flex items-center justify-center p-8 min-h-[100px]">
        <div className="flex items-center gap-3">
          <Loader className="animate-spin text-primary-600" size={20} />
          <p className="text-sm font-medium text-slate-500">Retrieving environment state...</p>
        </div>
      </div>
    )
  }

  const stages = [
    {
      num: 1,
      name: 'Credentials',
      description: 'Verify Snowflake connection',
      status: setupStatus.stage_1,
      action: null,
      icon: <Key className="text-primary-500" size={24} />,
    },
    {
      num: 2,
      name: 'Database',
      description: 'Create INTERLOCK_DB and INTERLOCK_CONTROLS schema',
      status: setupStatus.stage_2,
      action: () => createDatabase.mutate(),
      isLoading: createDatabase.isPending,
      icon: <Database className="text-primary-500" size={24} />,
    },
    {
      num: 3,
      name: 'Control Tables',
      description: 'Create all required governance tables',
      status: setupStatus.stage_3,
      action: () => createControlTables.mutate(),
      isLoading: createControlTables.isPending,
      icon: <Table className="text-primary-500" size={24} />,
    },
    {
      num: 4,
      name: 'Permissions',
      description: 'Grant necessary permissions',
      status: setupStatus.stage_4,
      action: () => verifyPermissions.mutate(),
      isLoading: verifyPermissions.isPending,
      icon: <ShieldCheck className="text-primary-500" size={24} />,
    },
  ]

  if (isCollapsed) {
    return (
      <div className="flex items-center justify-between group cursor-pointer p-4 px-6 md:p-6 md:px-8" onClick={() => setIsCollapsed(false)}>
        <div className="flex items-center gap-6">
          <div className={`p-3 rounded-xl ${setupStatus.overall_complete ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'}`}>
            {setupStatus.overall_complete ? <ShieldCheck size={24} /> : <AlertTriangle size={24} />}
          </div>

          <div className="flex flex-col md:flex-row md:items-center gap-2 md:gap-6">
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold dark:text-white uppercase tracking-tight">
                {setupStatus.overall_complete ? 'App Infrastructure Complete' : 'Setup Action Required'}
              </h3>
              {setupStatus.overall_complete && <CheckCircle size={14} className="text-emerald-500" />}
            </div>

            <div className="hidden md:block h-4 w-px bg-slate-200 dark:bg-slate-700" />

            <div className="flex items-center gap-3">
              <EnvironmentBadge
                account={setupStatus.stage_1?.account}
                connected={setupStatus.stage_1?.complete}
              />
              <span className={`text-[10px] font-bold uppercase tracking-widest whitespace-nowrap ${setupStatus.overall_complete ? 'text-emerald-600' : 'text-amber-600'}`}>
                {setupStatus.completion_pct}% Configured
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <button
            className="hidden md:flex items-center gap-2 px-4 py-2 text-[10px] font-bold uppercase tracking-widest text-slate-400 hover:text-primary-600 transition-colors"
          >
            Manage Setup
            <Settings size={14} />
          </button>
          <div className="w-8 h-8 rounded-full bg-slate-50 dark:bg-slate-900 flex items-center justify-center text-slate-400 group-hover:text-primary-600 group-hover:bg-primary-50 transition-all">
            <ChevronDown size={18} />
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-8 pb-6 border-b border-gray-100 dark:border-gray-700">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-3 mb-2">
            <Wand2 className="text-primary-600" size={28} />
            Setup Wizard
          </h2>
          <p className="text-slate-600 dark:text-slate-400 text-sm">
            Initialize your Snowflake governance infrastructure
          </p>
        </div>
        <div className="flex items-center gap-3">
          <EnvironmentBadge
            account={setupStatus.stage_1?.account}
            connected={setupStatus.stage_1?.complete}
          />
          <button
            onClick={() => setIsCollapsed(true)}
            className="p-2 hover:bg-slate-100 dark:hover:bg-gray-700 rounded-lg text-slate-400 transition-colors"
          >
            <ChevronUp size={20} />
          </button>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium">Progress</span>
          <span className="text-lg font-bold text-primary-600">{setupStatus.completion_pct}%</span>
        </div>
        <div className="w-full bg-slate-200 dark:bg-slate-700 rounded-full h-2">
          <div
            className="bg-primary-600 h-2 rounded-full transition-all duration-300"
            style={{ width: `${setupStatus.completion_pct}%` }}
          />
        </div>
      </div>

      {/* Stages */}
      <div className="space-y-3">
        {stages.map((stage, idx) => (
          <div key={stage.num}>
            {/* Stage Card */}
            <div className="card">
              <div className="flex items-start justify-between">
                <div className="flex items-start space-x-4 flex-1">
                  {/* Status Icon */}
                  <div className="flex-shrink-0 pt-1">
                    <div className="text-2xl">{stage.icon}</div>
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2">
                      <h3 className="text-lg font-semibold">
                        Stage {stage.num}: {stage.name}
                      </h3>
                      {stage.status.complete && (
                        <CheckCircle className="text-green-600 dark:text-green-400" size={20} />
                      )}
                    </div>
                    <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
                      {stage.description}
                    </p>
                    <p className="text-xs text-slate-500 dark:text-slate-500 mt-2">
                      {stage.status.message}
                    </p>
                    {stage.num === 3 && stage.status.invalid_tables && stage.status.invalid_tables.length > 0 && (
                      <div className="mt-2 p-2 bg-red-50 dark:bg-red-900/10 rounded border border-red-100 dark:border-red-900/20">
                        <p className="text-xs font-semibold text-red-700 dark:text-red-400">Missing/Invalid Tables:</p>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {stage.status.invalid_tables.map(table => (
                            <span key={table} className="text-[10px] px-1.5 py-0.5 bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-300 rounded uppercase font-mono">
                              {table}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Action Button */}
                {stage.action && (
                  <button
                    onClick={stage.action}
                    disabled={stage.status.complete || stage.isLoading}
                    className={`px-5 py-2 rounded-lg font-medium text-sm transition-colors flex-shrink-0 ml-4 whitespace-nowrap ${stage.status.complete
                      ? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 cursor-default'
                      : 'bg-primary-600 hover:bg-primary-700 text-white disabled:bg-slate-400'
                      }`}
                  >
                    {stage.isLoading ? (
                      <span className="flex items-center space-x-2">
                        <Loader size={14} className="animate-spin" />
                        <span>Running</span>
                      </span>
                    ) : stage.status.complete ? (
                      '✓ Complete'
                    ) : (
                      'Setup'
                    )}
                  </button>
                )}
              </div>
            </div>

            {/* Connector */}
            {idx < stages.length - 1 && (
              <div className="flex justify-start pl-11 mb-1">
                <div
                  className={`w-0.5 h-4 ${stage.status.complete
                    ? 'bg-green-400 dark:bg-green-500'
                    : 'bg-slate-300 dark:bg-slate-600'
                    }`}
                />
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Success State */}
      {setupStatus.overall_complete && (
        <div className="card bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800 mt-6">
          <div className="flex items-start space-x-3">
            <CheckCircle className="text-green-600 dark:text-green-400 flex-shrink-0" size={24} />
            <div>
              <h4 className="font-semibold text-green-900 dark:text-green-200">Setup Complete!</h4>
              <p className="text-sm text-green-700 dark:text-green-300 mt-1">
                Your Snowflake governance infrastructure is fully configured. You can now explore
                RBAC orchestration features.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

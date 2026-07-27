import {
  CheckCircle,
  Loader,
  Key,
  Database,
  Table,
  ShieldCheck,
  Wand2
} from 'lucide-react'
import { useSetupStatus, useCreateDatabase, useCreateControlTables, useVerifyPermissions } from '@/hooks/useSetup'
import EnvironmentBadge from './EnvironmentBadge'

export default function SetupWizardModal() {
  const { data: setupStatus, isLoading } = useSetupStatus()
  const createDatabase = useCreateDatabase()
  const createControlTables = useCreateControlTables()
  const verifyPermissions = useVerifyPermissions()

  if (isLoading || !setupStatus) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <Loader className="animate-spin mx-auto mb-4" size={32} />
          <p className="text-slate-600">Loading setup status...</p>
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

  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-3 mb-3">
          <Wand2 className="text-primary-600" size={28} />
          Setup Wizard
        </h2>
        <div className="flex items-center justify-between">
          <p className="text-slate-600 dark:text-slate-400">
            Initialize your Snowflake governance infrastructure
          </p>
          <EnvironmentBadge
            account={setupStatus.stage_1?.account}
            connected={setupStatus.stage_1?.complete}
          />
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

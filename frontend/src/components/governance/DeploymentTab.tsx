import { useState } from 'react'
import {
  useManagedDatabases,
  useDeploymentPlan,
  useDeployDatabaseRoles,
} from '@/hooks/useDatabase'
import { Loader, Rocket, Copy, CheckCircle, AlertCircle } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'

export default function DeploymentTab() {
  const [selectedDatabase, setSelectedDatabase] = useState('')
  const { data: databases } = useManagedDatabases()
  const { data: plan, isLoading: planLoading } = useDeploymentPlan(selectedDatabase)
  const deployAllRoles = useDeployDatabaseRoles(selectedDatabase)
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null)

  const copyToClipboard = (text: string, index: number) => {
    navigator.clipboard.writeText(text)
    setCopiedIndex(index)
    setTimeout(() => setCopiedIndex(null), 2000)
  }

  return (
    <div className="space-y-6">
      <Card>
        <label className="block text-sm font-medium mb-3 text-slate-700 dark:text-slate-300">
          Target Database
        </label>
        <select
          value={selectedDatabase}
          onChange={(e) => setSelectedDatabase(e.target.value)}
          className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-sm focus:ring-2 focus:ring-primary-500/20 outline-none transition-all"
        >
          <option value="">Select database to review plan...</option>
          {databases?.map((db) => (
            <option key={db.database_name} value={db.database_name}>
              {db.database_name}
            </option>
          ))}
        </select>
      </Card>

      {selectedDatabase && (
        <>
          {planLoading ? (
            <Card className="flex flex-col items-center justify-center h-48 space-y-4">
              <Loader className="animate-spin text-primary-600" size={24} />
              <p className="text-slate-500 text-sm">Calculating deployment plan...</p>
            </Card>
          ) : plan ? (
            <>
              <Card className="bg-slate-50 dark:bg-slate-900/50">
                <div className="flex items-start justify-between">
                  <div>
                    <div className="text-sm text-slate-600 dark:text-slate-400">
                      Statements to Deploy
                    </div>
                    <div className="text-3xl font-bold mt-1 text-slate-900 dark:text-white">
                      {plan.total_statements}
                    </div>
                  </div>
                  <Button
                    onClick={() => deployAllRoles.mutate()}
                    isLoading={deployAllRoles.isPending}
                    disabled={plan.total_statements === 0}
                    variant="success"
                    className="flex items-center space-x-2"
                  >
                    <Rocket size={16} />
                    <span>Execute Deployment</span>
                  </Button>
                </div>
              </Card>

              <Card noPadding>
                <div className="p-4 bg-slate-900 dark:bg-slate-950 flex items-center justify-between">
                  <h4 className="text-sm font-semibold text-white">DDL Statements</h4>
                  <span className="text-xs text-slate-400">Preview generated code</span>
                </div>
                <div className="overflow-x-auto max-h-[500px] overflow-y-auto">
                  {plan.statements.map((statement: string, idx: number) => (
                    <div
                      key={idx}
                      className="border-b border-slate-200 dark:border-slate-700 p-4 hover:bg-slate-50 dark:hover:bg-slate-900/40 transition-colors group"
                    >
                      <div className="flex items-start justify-between gap-4 mb-2">
                        <span className="text-xs font-mono text-slate-400 flex-shrink-0">
                          Statement {idx + 1}
                        </span>
                        <button
                          onClick={() => copyToClipboard(statement, idx)}
                          className="p-1.5 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300 opacity-0 group-hover:opacity-100 transition-opacity"
                          title="Copy to clipboard"
                        >
                          {copiedIndex === idx ? (
                            <CheckCircle size={16} className="text-green-600" />
                          ) : (
                            <Copy size={16} />
                          )}
                        </button>
                      </div>
                      <code className="text-xs font-mono text-slate-700 dark:text-slate-300 whitespace-pre-wrap break-words leading-relaxed">
                        {statement}
                      </code>
                    </div>
                  ))}
                </div>
              </Card>

              {deployAllRoles.isSuccess && (
                <div className="flex items-start space-x-3 p-4 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded-xl border border-green-200 dark:border-green-800">
                  <CheckCircle size={18} className="flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-sm font-semibold">Deployment Success</p>
                    <p className="text-xs mt-1opacity-80">
                      Standardized roles and grants have been successfully applied to {selectedDatabase}.
                    </p>
                  </div>
                </div>
              )}

              {deployAllRoles.isError && (
                <div className="flex items-start space-x-3 p-4 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-xl border border-red-200 dark:border-red-800">
                  <AlertCircle size={18} className="flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-sm font-semibold">Deployment Failed</p>
                    <p className="text-xs mt-1 opacity-80">
                      An error occurred while executing DDL statements. Please check the logs and permissions.
                    </p>
                  </div>
                </div>
              )}
            </>
          ) : (
            <Card className="p-12 text-center text-slate-500 italic">
              No deployment plan available for this database.
            </Card>
          )}
        </>
      )}
    </div>
  )
}

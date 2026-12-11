import { AlertTriangle, Loader, AlertCircle, Eye } from 'lucide-react'
import { ExpiredGrant } from '@/types/auto-revoke'
import { useTriggerAutoRevoke } from '@/hooks/useAutoRevoke'
import { useProviderName } from '@/hooks/useProvider'

interface ExpiredGrantsTabProps {
  grants: ExpiredGrant[]
}

export const ExpiredGrantsTab = ({ grants }: ExpiredGrantsTabProps) => {
  const providerName = useProviderName()
  const triggerAutoRevoke = useTriggerAutoRevoke()

  const result = triggerAutoRevoke.data
  // The real revoke only unlocks after a dry run that found something to revoke.
  const previewed = !!result?.dry_run && result.total_expired > 0
  const lastRunWasReal = !!result && !result.dry_run

  const handlePreview = () => triggerAutoRevoke.mutate({ dry_run: true })

  const handleRevoke = () => {
    if (confirm('Are you sure you want to revoke all expired grants? This action cannot be undone.')) {
      triggerAutoRevoke.mutate({ dry_run: false })
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold flex items-center space-x-2">
          <AlertTriangle size={20} className="text-yellow-500" />
          <span>Expired & Near-Expiration Grants</span>
        </h3>
        <div className="flex items-center space-x-2">
          <button
            onClick={handlePreview}
            disabled={triggerAutoRevoke.isPending || grants.length === 0}
            className="px-4 py-2 border border-slate-300 dark:border-slate-600 hover:bg-slate-50 dark:hover:bg-slate-800 disabled:opacity-50 rounded-lg flex items-center space-x-2 transition-colors"
          >
            <Eye size={16} />
            <span>Preview (dry run)</span>
          </button>
          <button
            onClick={handleRevoke}
            disabled={triggerAutoRevoke.isPending || !previewed}
            title={previewed ? undefined : 'Run a dry-run preview first'}
            className="px-4 py-2 bg-red-600 hover:bg-red-700 disabled:bg-slate-400 text-white rounded-lg flex items-center space-x-2 transition-colors shadow-sm"
          >
            {triggerAutoRevoke.isPending ? (
              <Loader size={16} className="animate-spin" />
            ) : (
              <AlertTriangle size={16} />
            )}
            <span>Revoke Expired Now</span>
          </button>
        </div>
      </div>

      {result?.dry_run && (
        <div
          data-testid="dry-run-result"
          className="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg text-sm"
        >
          <p className="font-semibold">{result.message}</p>
          {(result.planned_revocations ?? []).length > 0 && (
            <ul className="mt-2 space-y-1 font-mono text-xs">
              {result.planned_revocations!.map((r) => (
                <li key={r.binding_id || `${r.role_name}:${r.grantee_name}`}>
                  Revoke {r.role_name} from {r.grantee_name} ({r.grantee_type})
                </li>
              ))}
            </ul>
          )}
          {result.total_expired === 0 && (
            <p className="mt-1 text-slate-500">Nothing to revoke, so the real revoke stays disabled.</p>
          )}
        </div>
      )}

      {lastRunWasReal && (
        <div
          role="status"
          className={`p-4 rounded-lg text-sm border ${
            result.failed_count > 0
              ? 'bg-red-50 border-red-200 text-red-700'
              : 'bg-green-50 border-green-200 text-green-700'
          }`}
        >
          <p className="font-semibold">{result.message}</p>
          {(result.errors ?? []).map((e) => (
            <p key={e} className="text-xs mt-1">{e}</p>
          ))}
        </div>
      )}

      <div className="card p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-slate-50 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-700">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold">User</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Role</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Expiration</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
              {grants.map((grant, idx) => (
                <tr
                  key={idx}
                  className={`hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors ${
                    grant.days_until_expiration < 0 ? 'bg-red-50/50 dark:bg-red-900/10' : ''
                  }`}
                >
                  <td className="px-6 py-4 font-medium">{grant.user_name}</td>
                  <td className="px-6 py-4">
                    <span className="font-mono text-sm">{grant.role_name}</span>
                  </td>
                  <td className="px-6 py-4 text-sm text-slate-600 dark:text-slate-400">
                    {new Date(grant.expiration_date).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 rounded text-xs font-semibold ${
                        grant.days_until_expiration < 0
                          ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300'
                          : grant.days_until_expiration < 7
                            ? 'bg-yellow-100 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300'
                            : 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                      }`}
                    >
                      {grant.days_until_expiration < 0
                        ? 'EXPIRED'
                        : grant.days_until_expiration === 0
                          ? 'EXPIRES TODAY'
                          : `${grant.days_until_expiration} days left`}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!grants.length && (
            <div className="p-8 text-center text-slate-500 italic">
              No expired or near-expiration grants found.
            </div>
          )}
        </div>
      </div>

      {triggerAutoRevoke.isError && (
        <div className="flex items-start space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded border border-red-200">
          <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
          <span className="text-sm font-medium">
            {`Failed to ${triggerAutoRevoke.variables?.dry_run === false ? 'run' : 'preview'} auto-revoke. Please check ${providerName} connectivity.`}
          </span>
        </div>
      )}
    </div>
  )
}

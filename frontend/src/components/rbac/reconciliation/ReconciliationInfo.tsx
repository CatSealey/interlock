import { Info } from 'lucide-react'
import { useProviderName } from '@/hooks/useProvider'

export function ReconciliationInfo() {
  const providerName = useProviderName()
  return (
    <div className="p-6 bg-indigo-50 dark:bg-indigo-900/10 border border-indigo-100 dark:border-indigo-900/30 rounded-2xl">
      <div className="flex items-start gap-4">
        <div className="p-2 bg-indigo-100 dark:bg-indigo-800 rounded-xl text-indigo-600 dark:text-indigo-400">
          <Info size={20} />
        </div>
        <div>
          <h4 className="font-bold text-indigo-900 dark:text-indigo-100 mb-2">Understanding Governance Drift</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <p className="text-xs text-indigo-700 dark:text-indigo-300">
              <strong className="block mb-0.5">Expected State:</strong>
              The target configuration defined in your code-as-governance source of truth.
            </p>
            <p className="text-xs text-indigo-700 dark:text-indigo-300">
              <strong className="block mb-0.5">Actual State:</strong>
              {`The current live configuration discovered in your ${providerName} account.`}
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

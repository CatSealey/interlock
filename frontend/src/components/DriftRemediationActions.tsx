import { useState } from 'react'
import { useReconciliationDrift } from '@/hooks/useRBAC'
import {
  Loader,
  AlertCircle,
  CheckCircle,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'

interface RemediationItem {
  id: string
  type: 'missing_role' | 'extra_role' | 'permission_mismatch' | 'user_mismatch'
  severity: 'low' | 'medium' | 'high' | 'critical'
  description: string
  current_state: string
  expected_state: string
  remediation_action: string
}

export default function DriftRemediationActions() {
  const [selectedItems, setSelectedItems] = useState<Set<string>>(new Set())
  const [expandedItems, setExpandedItems] = useState<Set<string>>(new Set())
  const [isRemediating, setIsRemediating] = useState(false)

  const { data: driftData, isLoading, isError } = useReconciliationDrift()

  const drift = driftData?.drift_items as RemediationItem[] | undefined

  const toggleItemSelection = (itemId: string) => {
    const newSelected = new Set(selectedItems)
    if (newSelected.has(itemId)) {
      newSelected.delete(itemId)
    } else {
      newSelected.add(itemId)
    }
    setSelectedItems(newSelected)
  }

  const toggleExpanded = (itemId: string) => {
    const newExpanded = new Set(expandedItems)
    if (newExpanded.has(itemId)) {
      newExpanded.delete(itemId)
    } else {
      newExpanded.add(itemId)
    }
    setExpandedItems(newExpanded)
  }

  const handleSelectAll = () => {
    if (selectedItems.size === drift?.length) {
      setSelectedItems(new Set())
    } else {
      setSelectedItems(new Set(drift?.map((d) => d.id) || []))
    }
  }

  const handleRemediate = async () => {
    if (selectedItems.size === 0) {
      alert('Please select items to remediate')
      return
    }

    setIsRemediating(true)
    try {
      const itemsToRemediate = drift?.filter((d) => selectedItems.has(d.id)) || []

      // Call remediation endpoint
      const response = await fetch(
        `http://localhost:8000/api/v1/rbac/reconciliation/remediate`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            items: itemsToRemediate.map((item) => ({
              id: item.id,
              type: item.type,
              action: item.remediation_action,
            })),
          }),
        }
      )

      if (response.ok) {
        alert('Remediation completed successfully')
        setSelectedItems(new Set())
      } else {
        alert('Failed to complete remediation')
      }
    } catch (error) {
      alert('Error during remediation: ' + error)
    } finally {
      setIsRemediating(false)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300'
      case 'high':
        return 'bg-orange-100 dark:bg-orange-900/20 text-orange-700 dark:text-orange-300'
      case 'medium':
        return 'bg-yellow-100 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300'
      default:
        return 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300'
    }
  }

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical':
        return <AlertTriangle size={16} className="text-red-600" />
      case 'high':
        return <AlertTriangle size={16} className="text-orange-600" />
      case 'medium':
        return <AlertCircle size={16} className="text-yellow-600" />
      default:
        return <CheckCircle size={16} className="text-blue-600" />
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <Loader className="animate-spin mr-2" size={32} />
        <p>Loading drift items...</p>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="flex items-start space-x-2 p-4 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg card">
        <AlertCircle size={20} className="flex-shrink-0 mt-0.5" />
        <span>Failed to load drift data. Please try again.</span>
      </div>
    )
  }

  if (!drift || drift.length === 0) {
    return (
      <div className="p-8 text-center card">
        <CheckCircle size={48} className="mx-auto text-green-600 mb-4" />
        <h3 className="text-lg font-semibold">No Drift Detected</h3>
        <p className="text-slate-600 dark:text-slate-400 mt-2">
          All roles and permissions are in sync with the expected state.
        </p>
      </div>
    )
  }

  const criticalCount = drift.filter((d) => d.severity === 'critical').length
  const highCount = drift.filter((d) => d.severity === 'high').length

  return (
    <div className="space-y-6">
      {/* Header & Summary */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">Remediation Actions</h3>
          <div className="text-sm text-slate-600 dark:text-slate-400">
            {selectedItems.size} of {drift.length} selected
          </div>
        </div>

        {/* Summary Stats */}
        <div className="grid grid-cols-4 gap-4 mb-6">
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Total Items
            </div>
            <div className="text-2xl font-bold">{drift.length}</div>
          </div>
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Critical
            </div>
            <div className="text-2xl font-bold text-red-600">{criticalCount}</div>
          </div>
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              High
            </div>
            <div className="text-2xl font-bold text-orange-600">
              {highCount}
            </div>
          </div>
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Selected
            </div>
            <div className="text-2xl font-bold">{selectedItems.size}</div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex space-x-3">
          <button
            onClick={handleSelectAll}
            className="px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800 text-sm font-medium transition-colors"
          >
            {selectedItems.size === drift.length ? 'Deselect All' : 'Select All'}
          </button>
          <button
            onClick={handleRemediate}
            disabled={selectedItems.size === 0 || isRemediating}
            className="px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg text-sm font-medium transition-colors flex items-center space-x-2"
          >
            {isRemediating && (
              <Loader size={16} className="animate-spin" />
            )}
            <span>
              Remediate {selectedItems.size > 0 ? `(${selectedItems.size})` : ''}
            </span>
          </button>
        </div>
      </div>

      {/* Drift Items List */}
      <div className="space-y-3">
        {drift.map((item) => {
          const isSelected = selectedItems.has(item.id)
          const isExpanded = expandedItems.has(item.id)

          return (
            <div
              key={item.id}
              className="card border border-slate-200 dark:border-slate-700 overflow-hidden"
            >
              {/* Item Header */}
              <div className="flex items-center space-x-4 p-4 cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-900/50" onClick={() => toggleExpanded(item.id)}>
                {/* Checkbox */}
                <input
                  type="checkbox"
                  checked={isSelected}
                  onChange={() => toggleItemSelection(item.id)}
                  onClick={(e) => e.stopPropagation()}
                  className="w-5 h-5 rounded"
                />

                {/* Icon */}
                {getSeverityIcon(item.severity)}

                {/* Content */}
                <div className="flex-1">
                  <div className="font-medium">{item.description}</div>
                  <div className="text-xs text-slate-500 mt-1">
                    Type: {item.type.replace(/_/g, ' ')}
                  </div>
                </div>

                {/* Severity Badge */}
                <span
                  className={`px-3 py-1 rounded-full text-xs font-medium ${getSeverityColor(
                    item.severity
                  )}`}
                >
                  {item.severity.toUpperCase()}
                </span>

                {/* Expand Icon */}
                {isExpanded ? (
                  <ChevronUp size={20} className="text-slate-400" />
                ) : (
                  <ChevronDown size={20} className="text-slate-400" />
                )}
              </div>

              {/* Item Details */}
              {isExpanded && (
                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 border-t border-slate-200 dark:border-slate-700 space-y-4">
                  {/* Current State */}
                  <div>
                    <div className="text-xs font-semibold text-slate-600 dark:text-slate-400 uppercase">
                      Current State
                    </div>
                    <code className="block mt-1 p-2 bg-white dark:bg-slate-800 rounded text-xs font-mono overflow-x-auto">
                      {item.current_state}
                    </code>
                  </div>

                  {/* Expected State */}
                  <div>
                    <div className="text-xs font-semibold text-slate-600 dark:text-slate-400 uppercase">
                      Expected State
                    </div>
                    <code className="block mt-1 p-2 bg-white dark:bg-slate-800 rounded text-xs font-mono overflow-x-auto">
                      {item.expected_state}
                    </code>
                  </div>

                  {/* Remediation Action */}
                  <div>
                    <div className="text-xs font-semibold text-slate-600 dark:text-slate-400 uppercase">
                      Remediation Action
                    </div>
                    <div className="mt-1 p-2 bg-blue-50 dark:bg-blue-900/20 rounded text-sm text-blue-700 dark:text-blue-300">
                      {item.remediation_action}
                    </div>
                  </div>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

import { useMemo, useState } from 'react'
import {
  AlertTriangle,
  CheckCircle,
  Filter,
  Search,
  ShieldAlert,
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { StandardCard } from '@/components/ui/StandardCard'
import { useResolveSoDViolation, useScanSoDViolations } from '@/hooks/useSoD'
import { describeApiError } from '@/utils/apiError'
import type { SoDViolation } from '@/types/sod'
import { SEVERITY_FILTERS, severityColor } from './severity'

interface ViolationScannerTabProps {
  violations: SoDViolation[]
}

/** Open violations with a severity filter and an on-demand toxic-combination scan. */
export function ViolationScannerTab({ violations }: ViolationScannerTabProps) {
  const [severity, setSeverity] = useState('ALL')
  const scan = useScanSoDViolations()
  const resolve = useResolveSoDViolation()

  const open = useMemo(
    () =>
      violations.filter(
        (v) => !v.is_resolved && (severity === 'ALL' || v.severity.toUpperCase() === severity),
      ),
    [violations, severity],
  )
  const result = scan.data

  return (
    <div className="space-y-6">
      <StandardCard
        title="Live Violation Scanner"
        subtitle="Detecting toxic privilege combinations across the RBAC graph"
        icon={<ShieldAlert size={20} />}
        iconColor="text-orange-600"
        extra={
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 px-3 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl">
              <Filter size={14} className="text-gray-400" />
              <Select
                aria-label="Severity filter"
                className="bg-transparent border-0 !p-0 !rounded-none"
                value={severity}
                onChange={(e) => setSeverity(e.target.value)}
                options={SEVERITY_FILTERS}
              />
            </div>
            <Button
              variant="primary"
              size="sm"
              icon={<Search size={14} />}
              isLoading={scan.isPending}
              onClick={() => scan.mutate()}
            >
              Scan for Violations
            </Button>
          </div>
        }
      >
        {scan.isPending && (
          <p className="mb-4 text-sm text-gray-500" role="status">
            Scanning role assignments and inheritance...
          </p>
        )}

        {scan.isError && (
          <div
            role="alert"
            className="mb-4 p-4 bg-red-50 dark:bg-red-900/20 border border-red-100 dark:border-red-900/30 rounded-xl flex items-center gap-3 text-red-700 dark:text-red-400"
          >
            <AlertTriangle size={20} />
            <p className="font-medium">Scan failed: {describeApiError(scan.error)}</p>
          </div>
        )}

        {result && !scan.isPending && (
          <div
            data-testid="scan-result"
            className="mb-4 p-4 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl text-sm text-gray-700 dark:text-gray-300"
          >
            <p className="font-bold">
              Scan complete: {result.new_violation_count} new violation
              {result.new_violation_count === 1 ? '' : 's'}, {result.already_open_count} already open
            </p>
            <p className="text-xs text-gray-500 mt-1">
              {result.users_evaluated} user(s) checked against {result.constraints_scanned} enabled
              constraint(s).
            </p>
            {result.warnings.map((w) => (
              <p key={w} className="text-xs text-amber-600 mt-1">
                {w}
              </p>
            ))}
          </div>
        )}

        {open.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 bg-gray-50/50 dark:bg-gray-900/30 rounded-2xl border-2 border-dashed border-gray-100 dark:border-gray-800">
            <CheckCircle size={64} className="text-green-500 mb-4 opacity-20" />
            <p className="font-bold text-gray-700 dark:text-gray-300 text-lg">
              No open violations{severity === 'ALL' ? '' : ` at ${severity} severity`}
            </p>
            <p className="text-gray-500 text-sm mt-1">
              {result
                ? 'The last scan found nothing outstanding.'
                : 'Run a scan to check current role assignments against the constraints.'}
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {open.map((violation) => (
              <div
                key={violation.violation_id}
                className="p-6 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-2xl shadow-xs hover:shadow-md transition-all"
              >
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                  <div className="flex items-start gap-4">
                    <div className="mt-1 p-2 bg-red-50 dark:bg-red-900/30 rounded-lg text-red-600">
                      <AlertTriangle size={20} />
                    </div>
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <h4 className="font-bold text-lg dark:text-white">{violation.user_or_role}</h4>
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${severityColor(violation.severity)}`}>
                          {violation.severity}
                        </span>
                      </div>
                      <p className="text-sm text-gray-500 mb-3">
                        Violation of{' '}
                        <span className="font-bold text-gray-700 dark:text-gray-300">{violation.constraint_name}</span>{' '}
                        detected
                      </p>
                      <div className="flex items-center gap-3">
                        <code className="px-2 py-1 bg-gray-100 dark:bg-gray-800 text-xs rounded border border-gray-200 dark:border-gray-700 text-red-600 dark:text-red-400">{violation.role_a}</code>
                        <span className="text-gray-300 font-bold">+</span>
                        <code className="px-2 py-1 bg-gray-100 dark:bg-gray-800 text-xs rounded border border-gray-200 dark:border-gray-700 text-red-600 dark:text-red-400">{violation.role_b}</code>
                      </div>
                    </div>
                  </div>
                  <Button
                    variant="primary"
                    size="sm"
                    isLoading={resolve.isPending}
                    onClick={() =>
                      resolve.mutate({
                        violation_id: violation.violation_id,
                        resolution_notes: 'Marked resolved from the SoD workspace',
                      })
                    }
                  >
                    Mark Resolved
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </StandardCard>
    </div>
  )
}

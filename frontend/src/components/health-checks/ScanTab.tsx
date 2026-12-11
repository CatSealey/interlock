import React from 'react'
import { RefreshCw, List } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { ScanResults } from './ScanResults'
import type { ScanRunDTO } from '@/types/health-checks'

interface ScanTabProps {
  title: string
  icon: React.ReactNode
  bullets: string[]
  buttonLabel: string
  idleHint: string
  mutation: {
    mutate: () => void
    isPending: boolean
    error: unknown
    data?: ScanRunDTO
  }
  /** Optional configuration controls (thresholds), rendered above the button. */
  controls?: React.ReactNode
}

export const ScanTab: React.FC<ScanTabProps> = ({
  title, icon, bullets, buttonLabel, idleHint, mutation, controls,
}) => (
  <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
    <StandardCard title={title} icon={icon}>
      <div className="space-y-6">
        <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg text-sm text-blue-700 dark:text-blue-300 border border-blue-100 dark:border-blue-800/50">
          <p className="font-semibold mb-1">What this scan does:</p>
          <ul className="list-disc list-inside space-y-1 opacity-80">
            {bullets.map((b) => <li key={b}>{b}</li>)}
          </ul>
        </div>
        {controls}
        <Button
          variant="primary"
          className="w-full"
          icon={<RefreshCw size={18} />}
          isLoading={mutation.isPending}
          onClick={() => mutation.mutate()}
        >
          {buttonLabel}
        </Button>
      </div>
    </StandardCard>
    <StandardCard title="Scan Results" icon={<List size={20} />}>
      <ScanResults
        result={mutation.data}
        isPending={mutation.isPending}
        error={mutation.error}
        idleHint={idleHint}
      />
    </StandardCard>
  </div>
)

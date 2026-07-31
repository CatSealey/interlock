import { CheckCircle2, Loader2, Circle } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'

interface Step {
  id: string
  label: string
}

interface OffboardingChecklistProps {
  steps: Step[]
  currentStep: number
}

export function OffboardingChecklist({ steps, currentStep }: OffboardingChecklistProps) {
  return (
  <Card
      title='Offboarding Checklist'
      subtitle='Progress of atomic de-provisioning'
      noPadding
  >
      <div className='divide-y divide-slate-50 dark:divide-slate-800'>
    {steps.map((step, i) => {
          const isComplete = currentStep > i
          const isInProgress = currentStep === i + 1
          const isPending = currentStep < i + 1

          return (
      <div
              key={step.id}
              className={`p-4 flex items-center justify-between transition-colors ${isInProgress ? 'bg-primary-50/30 dark:bg-primary-900/10' : ''}`}
      >
              <div className='flex items-center gap-3'>
        {isComplete ? (
                  <CheckCircle2 size={20} className='text-emerald-500' />
        ) : isInProgress ? (
                  <Loader2 size={20} className='text-primary-500 animate-spin' />
        ) : (
                  <Circle size={20} className='text-slate-200 dark:text-slate-700' />
        )}
        <span className={`text-sm font-bold ${isComplete ? 'text-emerald-800 dark:text-emerald-400' : isPending ? 'text-slate-400' : 'dark:text-white'}`}>
                  {step.label}
        </span>
              </div>
              <Badge
        variant={isComplete ? 'success' : isPending ? 'slate' : 'primary'}
        size='sm'
              >
        {isComplete ? 'Complete' : isInProgress ? 'In Progress' : 'Pending'}
              </Badge>
      </div>
          )
    })}
      </div>
  </Card>
  )
}

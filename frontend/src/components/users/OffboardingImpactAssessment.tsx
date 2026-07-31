
interface ImpactItem {
  label: string
  count: number
}

interface OffboardingImpactAssessmentProps {
  userName: string
  impactItems?: ImpactItem[]
}

export function OffboardingImpactAssessment({ userName, impactItems }: OffboardingImpactAssessmentProps) {
  if (!userName) return null

  // In a real app, these would come from an API or model
  const defaultImpact = [
  { label: 'Account Roles will be revoked', count: 4 },
  { label: 'Database Roles will be revoked', count: 2 },
  { label: 'Owned Objects will be reassigned', count: 12 },
  { label: 'Active SoD Exceptions will be terminated', count: 1 },
  ]

  const items = impactItems || defaultImpact

  return (
  <div className='p-4 bg-amber-50 dark:bg-amber-900/10 rounded-xl border border-amber-100 dark:border-amber-900/50'>
      <h4 className='text-xs font-black text-amber-800 dark:text-amber-400 uppercase mb-2 tracking-widest'>Impact Assessment</h4>
      <ul className='text-[10px] text-amber-700 dark:text-amber-500 space-y-1 font-medium'>
    {items.map((item, index) => (
          <li key={index} className='flex items-center gap-2'>
      <div className='w-1 h-1 bg-amber-400 rounded-full' />
      {item.count} {item.label}
          </li>
    ))}
      </ul>
  </div>
  )
}

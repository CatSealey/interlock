interface ImpactItem {
  label: string
  count: number
}

interface OffboardingImpactAssessmentProps {
  userName: string
  impactItems: ImpactItem[]
}

/** What executing the pipeline will change, from the live case record. */
export function OffboardingImpactAssessment({
  userName,
  impactItems,
}: OffboardingImpactAssessmentProps) {
  if (!userName || impactItems.length === 0) return null

  return (
    <div className="rounded-xl border border-amber-100 bg-amber-50 p-4 dark:border-amber-900/50 dark:bg-amber-900/10">
      <h4 className="mb-2 text-xs font-black uppercase tracking-widest text-amber-800 dark:text-amber-400">
        Impact Assessment
      </h4>
      <ul className="space-y-1 text-[10px] font-medium text-amber-700 dark:text-amber-500">
        {impactItems.map((item) => (
          <li key={item.label} className="flex items-center gap-2">
            <div className="h-1 w-1 rounded-full bg-amber-400" />
            {item.count} {item.label}
          </li>
        ))}
      </ul>
    </div>
  )
}

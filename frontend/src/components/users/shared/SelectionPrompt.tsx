import React from 'react'
import { Card } from '@/components/ui/Card'

interface SelectionPromptProps {
  icon: React.ReactNode
  title: string
  description: string
}

/** The "pick something first" panel used across the User Management tabs. */
export const SelectionPrompt: React.FC<SelectionPromptProps> = ({
  icon,
  title,
  description,
}) => (
  <Card className="flex flex-col items-center justify-center border-dashed p-12 text-center">
    <div className="mb-6 flex h-20 w-20 items-center justify-center rounded-2xl border border-slate-200 bg-slate-50 text-slate-300 shadow-sm dark:border-slate-700 dark:bg-slate-900">
      {icon}
    </div>
    <h4 className="mb-2 text-xl font-bold dark:text-white">{title}</h4>
    <p className="max-w-sm text-sm text-slate-500">{description}</p>
  </Card>
)

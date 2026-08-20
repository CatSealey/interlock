import { ReactNode } from 'react'

interface RbacTabHeaderProps {
    title: string
    description: string
    icon: ReactNode
    actions?: ReactNode
}

export function RbacTabHeader({ title, description, icon, actions }: RbacTabHeaderProps) {
    return (
        <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
            <div>
                <h2 className="flex items-center gap-2 text-2xl font-bold text-slate-900 dark:text-white">
                    <span className="text-primary-600">{icon}</span>
                    {title}
                </h2>
                <p className="mt-1 text-slate-600 dark:text-slate-400">{description}</p>
            </div>
            {actions && <div className="flex items-center gap-3">{actions}</div>}
        </div>
    )
}

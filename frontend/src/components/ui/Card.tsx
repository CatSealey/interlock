import React from 'react'

interface CardProps {
  children: React.ReactNode
  className?: string
  noPadding?: boolean
  title?: string | React.ReactNode
  subtitle?: string
  icon?: React.ReactNode
  iconColor?: string
  extra?: React.ReactNode
}

export const Card: React.FC<CardProps> = ({
  children,
  className = '',
  noPadding = false,
  title,
  subtitle,
  icon,
  iconColor = 'text-primary-600',
  extra
}) => {
  return (
    <div className={`bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 overflow-hidden ${className}`}>
      {(title || icon || extra) && (
        <div className="px-6 py-4 border-b border-slate-100 dark:border-slate-700 flex items-center justify-between">
          <div className="flex items-center gap-3">
            {icon && <div className={iconColor}>{icon}</div>}
            <div>
              {title && (
                typeof title === 'string'
                  ? <h3 className="text-lg font-semibold text-slate-900 dark:text-white uppercase tracking-tight">{title}</h3>
                  : title
              )}
              {subtitle && <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">{subtitle}</p>}
            </div>
          </div>
          {extra && <div>{extra}</div>}
        </div>
      )}
      <div className={noPadding ? '' : 'p-6'}>
        {children}
      </div>
    </div>
  )
}

export const CardHeader: React.FC<{ title: string; subtitle?: string; extra?: React.ReactNode }> = ({ title, subtitle, extra }) => (
  <div className="flex items-center justify-between mb-6">
    <div>
      <h3 className="text-lg font-semibold text-slate-900 dark:text-white uppercase tracking-tight">{title}</h3>
      {subtitle && <p className="text-xs text-slate-500 dark:text-slate-400 font-medium mt-1">{subtitle}</p>}
    </div>
    {extra && <div>{extra}</div>}
  </div>
)

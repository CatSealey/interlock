import React from 'react'

export interface TabItem {
  id: string
  label: string
  icon?: React.ReactNode | React.ElementType
}

interface TabsProps {
  items: TabItem[]
  activeId: string
  onChange: (id: string) => void
  variant?: 'underline' | 'pills'
  className?: string
}

export const Tabs: React.FC<TabsProps> = ({
  items,
  activeId,
  onChange,
  variant = 'underline',
  className = ''
}) => {
  const renderIcon = (icon: TabItem['icon'], isActive: boolean) => {
    if (!icon) return null
    if (React.isValidElement(icon)) return icon
    const Icon = icon as React.ElementType
    return <Icon size={18} className={isActive ? 'text-primary-600' : 'text-slate-400'} />
  }

  if (variant === 'pills') {
    return (
      <div className={`flex bg-slate-100 dark:bg-slate-900/50 p-1 rounded-xl gap-1 ${className}`}>
        {items.map((item) => {
          const isActive = activeId === item.id
          return (
            <button
              key={item.id}
              onClick={() => onChange(item.id)}
              className={`flex-1 px-4 py-2 rounded-lg text-sm font-semibold flex items-center justify-center gap-2 transition-all ${isActive
                ? 'bg-white dark:bg-slate-800 shadow-sm text-primary-600 ring-1 ring-slate-200 dark:ring-slate-700'
                : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-300 hover:bg-white/50 dark:hover:bg-slate-800/50'
              }`}
            >
              {renderIcon(item.icon, isActive)}
              <span>{item.label}</span>
            </button>
          )
        })}
      </div>
    )
  }

  return (
    <div className={`flex border-b border-slate-200 dark:border-slate-800 font-medium overflow-x-auto scrollbar-hide gap-1 ${className}`}>
      {items.map((item) => {
        const isActive = activeId === item.id
        return (
          <button
            key={item.id}
            onClick={() => onChange(item.id)}
            className={`flex items-center gap-2 px-6 py-4 text-sm font-semibold whitespace-nowrap border-b-2 transition-all duration-200 ${isActive
              ? "border-primary-600 text-primary-600"
              : "border-transparent text-slate-400 hover:text-slate-600 dark:hover:text-slate-300 hover:border-slate-300 dark:hover:border-slate-700"
            }`}
          >
            {renderIcon(item.icon, isActive)}
            {item.label}
          </button>
        )
      })}
    </div>
  )
}


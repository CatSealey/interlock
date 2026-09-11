interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string
  error?: string
  options: { label: string; value: string | number; disabled?: boolean }[]
  icon?: React.ReactNode
}

export function Select({
  label,
  error,
  options,
  icon,
  className = '',
  ...props
}: SelectProps) {
  return (
    <div className="w-full space-y-1.5">
      {label && (
        <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300">
          {label}
        </label>
      )}
      <div className="relative">
        {icon && (
          <div className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none">
            {icon}
          </div>
        )}
        <select
          className={`
      w-full appearance-none rounded-xl border bg-slate-50 px-4 py-2 text-sm transition-all outline-none
      dark:bg-slate-900 dark:text-white
      ${icon ? 'pl-10' : ''}
      ${error
      ? 'border-rose-500 focus:ring-2 focus:ring-rose-500/20'
      : 'border-slate-200 focus:border-primary-500 focus:ring-4 focus:ring-primary-500/10 dark:border-slate-700 dark:focus:border-primary-500/50'
    }
      ${props.disabled ? 'opacity-50 cursor-not-allowed' : ''}
      ${className}
    `}
          {...props}
        >
          {options.map((opt) => (
            <option key={opt.value} value={opt.value} disabled={opt.disabled}>
              {opt.label}
            </option>
          ))}
        </select>
        <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-slate-400">
          <svg
            className="h-4 w-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M19 9l-7 7-7-7"
            />
          </svg>
        </div>
      </div>
      {error && <p className="text-xs font-medium text-rose-500">{error}</p>}
    </div>
  )
}

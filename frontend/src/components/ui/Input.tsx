interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string
  error?: string
  icon?: React.ReactNode
}

export function Input({ label, error, icon, className = '', ...props }: InputProps) {
  return (
    <div className="w-full space-y-1.5">
      {label && (
        <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300">
          {label}
        </label>
      )}
      <div className="relative">
        {icon && (
          <div className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400">
            {icon}
          </div>
        )}
        <input
          className={`
      w-full rounded-xl border bg-slate-50 px-4 py-2 text-sm transition-all outline-none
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
        />
      </div>
      {error && <p className="text-xs font-medium text-rose-500">{error}</p>}
    </div>
  )
}

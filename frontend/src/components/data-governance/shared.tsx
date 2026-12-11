import React from 'react'

interface AxiosLikeError {
  response?: { data?: { error?: { message?: string }; detail?: string } }
  message?: string
}

/** Pull the API error envelope message (`{error:{message}}`) out of a failed request. */
export function apiErrorMessage(err: unknown, fallback = 'Request failed'): string {
  const e = err as AxiosLikeError | null
  return e?.response?.data?.error?.message ?? e?.response?.data?.detail ?? e?.message ?? fallback
}

export const LoadingState: React.FC<{ label?: string }> = ({ label = 'Loading...' }) => (
  <p role="status" className="text-sm text-gray-500 py-6 text-center">{label}</p>
)

export const ErrorState: React.FC<{ what: string; error?: unknown }> = ({ what, error }) => (
  <div role="alert" className="p-4 rounded-xl bg-rose-50 dark:bg-rose-900/20 text-rose-700 dark:text-rose-300 text-sm">
    Failed to load {what}{error ? `: ${apiErrorMessage(error)}` : ''}
  </div>
)

export const EmptyState: React.FC<{ message: string }> = ({ message }) => (
  <div className="p-8 text-center text-sm text-gray-500 bg-gray-50 dark:bg-gray-900/30 rounded-2xl border border-dashed border-gray-200 dark:border-gray-800">
    {message}
  </div>
)

export const MutationError: React.FC<{ error: unknown }> = ({ error }) =>
  error ? (
    <p role="alert" className="text-xs text-rose-600 mt-2">{apiErrorMessage(error)}</p>
  ) : null

export const StatTile: React.FC<{ label: string; value: React.ReactNode; hint?: string }> = ({ label, value, hint }) => (
  <div className="p-6 bg-gray-50/50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800">
    <p className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-1">{label}</p>
    <p className="text-2xl font-black dark:text-white">{value}</p>
    {hint && <p className="text-[10px] text-primary-600 font-bold mt-1 uppercase">{hint}</p>}
  </div>
)

export const inputClass =
  'px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white'

export const buttonClass =
  'px-4 py-2 rounded-xl text-sm font-bold bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-50'

export const formatDate = (iso?: string | null) => (iso ? new Date(iso).toLocaleString() : '-')

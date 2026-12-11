/** Pull the message out of the API's `{error: {message}}` envelope, falling back sensibly. */
export function errorMessage(error: unknown, fallback: string): string {
  const envelope = (error as { response?: { data?: { error?: { message?: string } } } })?.response
    ?.data?.error?.message
  if (envelope) return envelope
  if (error instanceof Error && error.message) return error.message
  return fallback
}

export const labelClass = 'block text-xs font-bold text-gray-400 uppercase tracking-widest mb-2'
export const inputClass =
  'w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white text-sm'

export const thClass =
  'px-4 py-3 text-[10px] font-bold text-gray-400 uppercase tracking-widest border-b border-gray-50 dark:border-gray-800'

export const EXPORT_FORMATS = [
  { label: 'Markdown', value: 'markdown' },
  { label: 'HTML', value: 'html' },
]


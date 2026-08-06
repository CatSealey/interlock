/** Pull the useful message out of an axios / FastAPI error response. */
export function describeApiError(error: unknown): string {
  const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data
    ?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((entry) =>
        typeof entry === 'string' ? entry : (entry as { msg?: string })?.msg || JSON.stringify(entry),
      )
      .join('; ')
  }
  if (error instanceof Error) return error.message
  return 'Unexpected error'
}

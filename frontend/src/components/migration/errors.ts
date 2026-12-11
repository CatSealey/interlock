/** Extract the API error envelope message ({"error": {"message"}}) or fall back. */
export function errorMessage(err: unknown, fallback: string): string {
  const e = err as { response?: { data?: { error?: { message?: string }; detail?: unknown } }; message?: string }
  const apiMsg = e?.response?.data?.error?.message
  if (apiMsg) return apiMsg
  const detail = e?.response?.data?.detail
  if (typeof detail === 'string') return detail
  return e?.message ? `${fallback}: ${e.message}` : fallback
}

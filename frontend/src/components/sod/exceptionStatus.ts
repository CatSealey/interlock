import type { SoDException } from '@/types/user-governance'

/** Audit sub-views. The backend stores PENDING_APPROVAL / PARTIALLY_APPROVED /
 *  APPROVED / REJECTED / EXECUTED; "Expired" is derived from expiration_date. */
export type ExceptionView = 'PENDING' | 'APPROVED' | 'EXPIRED' | 'DENIED'

export const EXCEPTION_VIEWS: { id: ExceptionView; label: string }[] = [
  { id: 'PENDING', label: 'Pending' },
  { id: 'APPROVED', label: 'Approved' },
  { id: 'EXPIRED', label: 'Expired' },
  { id: 'DENIED', label: 'Denied' },
]

export function isExpired(exception: SoDException, now: number = Date.now()): boolean {
  if (!exception.expiration_date) return false
  const at = Date.parse(exception.expiration_date)
  return !Number.isNaN(at) && at < now
}

/** Which sub-view an exception belongs to; rejected wins, then expiry. */
export function classifyException(
  exception: SoDException,
  now: number = Date.now(),
): ExceptionView {
  if (exception.status === 'REJECTED') return 'DENIED'
  if (isExpired(exception, now)) return 'EXPIRED'
  if (exception.status === 'APPROVED' || exception.status === 'EXECUTED') return 'APPROVED'
  return 'PENDING'
}

/** Exceptions that are still live: not denied, not expired. */
export function isActiveException(exception: SoDException, now: number = Date.now()): boolean {
  const view = classifyException(exception, now)
  return view === 'PENDING' || view === 'APPROVED'
}

/** Durations accepted for time-bound grants (see ALLOWED_EXPIRATION_DAYS in the API). */
export const DURATION_OPTIONS = [
  { label: '30 days', value: '30' },
  { label: '60 days', value: '60' },
  { label: '90 days', value: '90' },
]

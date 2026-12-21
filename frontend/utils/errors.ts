/** Extracts the backend's safe error message from a $fetch error. */
export function errorMessage(err: unknown, fallback = 'Something went wrong. Please try again.'): string {
  const data = (err as { data?: { message?: unknown } } | null)?.data
  return typeof data?.message === 'string' ? data.message : fallback
}

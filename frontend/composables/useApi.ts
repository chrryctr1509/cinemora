import type { ApiResponse } from '~/types/api'

/** Thin typed wrapper over the CINEMORA backend. All features go through this. */
export function useApi() {
  const base = useRuntimeConfig().public.apiBase
  return {
    get: <T>(path: string, query?: Record<string, unknown>, options?: { timeout?: number }) =>
      $fetch<ApiResponse<T>>(`${base}${path}`, { query, ...options }),
    /** Admin routes: sends the login cookie, also when the API is on another port during development. */
    admin: <T>(method: 'GET' | 'POST' | 'PUT' | 'DELETE', path: string, body?: Record<string, unknown> | File) =>
      $fetch<ApiResponse<T>>(`${base}/admin${path}`, { method, body, credentials: 'include', retry: 0 }),
  }
}

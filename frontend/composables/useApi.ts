import type { ApiResponse } from '~/types/api'

/** Thin typed wrapper over the CINEMORA backend. All features go through this. */
export function useApi() {
  const base = useRuntimeConfig().public.apiBase
  return {
    get: <T>(path: string, query?: Record<string, unknown>) =>
      $fetch<ApiResponse<T>>(`${base}${path}`, { query }),
  }
}
